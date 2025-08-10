#!/usr/bin/env python3
"""
UUID Generator WebAPI
Service that generates UUIDs using WebAPI.
"""

import argparse
import json
import logging
import sys
import uuid
from datetime import datetime
from typing import List, Optional

import uvicorn
from fastapi import FastAPI, HTTPException, Depends, Query
from pydantic import BaseModel
from sqlalchemy import create_engine, Column, BigInteger, String, Text, DateTime, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session, relationship
from sqlalchemy.sql import func

# Configuration
DEFAULT_CONFIG_FILE = "config.json"

# Database Models
Base = declarative_base()


class Generator(Base):
    __tablename__ = "generators"
    
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    uuid = Column(String(36), nullable=False, unique=True)
    name = Column(String(255), nullable=False, unique=True)
    description = Column(Text, nullable=True)
    created_at = Column(DateTime, nullable=False, default=func.now())
    updated_at = Column(DateTime, nullable=False, default=func.now(), onupdate=func.now())
    
    # Relationship
    uuid_records = relationship("UuidRecord", back_populates="generator")


class UuidRecord(Base):
    __tablename__ = "uuid_records"
    
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    uuid = Column(String(36), nullable=False, unique=True)
    timestamp = Column(DateTime, nullable=False)
    generator_id = Column(BigInteger, ForeignKey("generators.id"), nullable=True)
    created_at = Column(DateTime, nullable=False, default=func.now())
    updated_at = Column(DateTime, nullable=False, default=func.now(), onupdate=func.now())
    
    # Relationship
    generator = relationship("Generator", back_populates="uuid_records")


# Pydantic Models
class GeneratorCreate(BaseModel):
    name: str
    description: Optional[str] = None


class GeneratorUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None


class GeneratorResponse(BaseModel):
    id: int
    uuid: str
    name: str
    description: Optional[str]
    created_at: datetime
    
    class Config:
        from_attributes = True


class GeneratorUpdateResponse(BaseModel):
    id: int
    uuid: str
    name: str
    description: Optional[str]
    updated_at: datetime
    
    class Config:
        from_attributes = True


class UuidGenerateRequest(BaseModel):
    generator_uuid: Optional[str] = None


class UuidResponse(BaseModel):
    uuid: str
    timestamp: datetime
    generator: GeneratorResponse
    
    class Config:
        from_attributes = True


class UuidHistoryResponse(BaseModel):
    data: List[UuidResponse]
    total: int


class GeneratorListResponse(BaseModel):
    data: List[GeneratorResponse]
    total: int


# Global variables
engine = None
SessionLocal = None
app = FastAPI(title="UUID Generator WebAPI", description="Service that generates UUIDs using WebAPI")


def load_config(config_path: str) -> dict:
    """Load configuration from JSON file."""
    try:
        with open(config_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        logging.error(f"Configuration file '{config_path}' not found.")
        sys.exit(1)
    except json.JSONDecodeError as e:
        logging.error(f"Invalid JSON in configuration file '{config_path}': {e}")
        sys.exit(1)


def init_database(database_url: str):
    """Initialize database connection and create tables."""
    global engine, SessionLocal
    
    engine = create_engine(database_url)
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    
    # Create tables
    Base.metadata.create_all(bind=engine)
    
    # Initialize system generator
    init_system_generator()


def init_system_generator():
    """Initialize system generator if it doesn't exist."""
    db = SessionLocal()
    try:
        # Check if system generator exists
        system_generator = db.query(Generator).filter(Generator.id == 1).first()
        
        if not system_generator:
            # Create system generator
            system_uuid = str(uuid.uuid4())
            system_generator = Generator(
                id=1,
                uuid=system_uuid,
                name="SYSTEM",
                description="Default system generator"
            )
            db.add(system_generator)
            db.flush()  # Flush to get the ID
            
            # Record the system generator UUID creation
            uuid_record = UuidRecord(
                uuid=system_uuid,
                timestamp=datetime.utcnow(),
                generator_id=1
            )
            db.add(uuid_record)
            db.commit()
            
            logging.info("System generator initialized.")
        else:
            logging.info("System generator already exists.")
            
    except Exception as e:
        db.rollback()
        logging.error(f"Error initializing system generator: {e}")
        sys.exit(1)
    finally:
        db.close()


def get_db():
    """Get database session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.post("/api/uuid/generate", response_model=UuidResponse)
def generate_uuid(request: UuidGenerateRequest, db: Session = Depends(get_db)):
    """Generate a new UUID and store it in the database."""
    # Determine which generator to use
    if request.generator_uuid:
        generator = db.query(Generator).filter(Generator.uuid == request.generator_uuid).first()
        if not generator:
            raise HTTPException(status_code=400, detail="Generator not found")
    else:
        # Use system generator (ID=1)
        generator = db.query(Generator).filter(Generator.id == 1).first()
        if not generator:
            raise HTTPException(status_code=500, detail="System generator not found")
    
    # Generate new UUID
    new_uuid = str(uuid.uuid4())
    timestamp = datetime.utcnow()
    
    # Create UUID record
    uuid_record = UuidRecord(
        uuid=new_uuid,
        timestamp=timestamp,
        generator_id=generator.id
    )
    
    try:
        db.add(uuid_record)
        db.commit()
        db.refresh(uuid_record)
        
        # Return response
        return UuidResponse(
            uuid=new_uuid,
            timestamp=timestamp,
            generator=GeneratorResponse.from_orm(generator)
        )
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Failed to create UUID record: {str(e)}")


@app.get("/api/uuid/history", response_model=UuidHistoryResponse)
def get_uuid_history(
    limit: int = Query(100, ge=1, le=1000),
    offset: int = Query(0, ge=0),
    generator_id: Optional[int] = Query(None),
    generator_uuid: Optional[str] = Query(None),
    db: Session = Depends(get_db)
):
    """Retrieve UUID generation history."""
    query = db.query(UuidRecord).join(Generator)
    
    # Apply filters
    if generator_id:
        query = query.filter(UuidRecord.generator_id == generator_id)
    if generator_uuid:
        query = query.filter(Generator.uuid == generator_uuid)
    
    # Get total count
    total = query.count()
    
    # Apply pagination and order
    records = query.order_by(UuidRecord.created_at.desc()).offset(offset).limit(limit).all()
    
    # Format response
    data = []
    for record in records:
        data.append(UuidResponse(
            uuid=record.uuid,
            timestamp=record.timestamp,
            generator=GeneratorResponse.from_orm(record.generator)
        ))
    
    return UuidHistoryResponse(data=data, total=total)


@app.post("/api/generators", response_model=GeneratorResponse)
def register_generator(request: GeneratorCreate, db: Session = Depends(get_db)):
    """Register a new generator and record the generator UUID creation."""
    # Generate UUID for the new generator
    generator_uuid = str(uuid.uuid4())
    
    # Create generator
    generator = Generator(
        uuid=generator_uuid,
        name=request.name,
        description=request.description
    )
    
    try:
        db.add(generator)
        db.flush()  # Flush to get the ID
        
        # Record the generator UUID creation using system generator
        system_generator = db.query(Generator).filter(Generator.id == 1).first()
        if system_generator:
            uuid_record = UuidRecord(
                uuid=generator_uuid,
                timestamp=datetime.utcnow(),
                generator_id=1  # System generator
            )
            db.add(uuid_record)
        
        db.commit()
        db.refresh(generator)
        
        return GeneratorResponse.from_orm(generator)
        
    except Exception as e:
        db.rollback()
        if "Duplicate entry" in str(e):
            raise HTTPException(status_code=400, detail="Generator name already exists")
        raise HTTPException(status_code=500, detail=f"Failed to create generator: {str(e)}")


@app.get("/api/generators", response_model=GeneratorListResponse)
def get_generators(
    limit: int = Query(100, ge=1, le=1000),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db)
):
    """Retrieve list of generators."""
    # Get total count
    total = db.query(Generator).count()
    
    # Get generators with pagination
    generators = db.query(Generator).order_by(Generator.created_at.desc()).offset(offset).limit(limit).all()
    
    # Format response
    data = [GeneratorResponse.from_orm(gen) for gen in generators]
    
    return GeneratorListResponse(data=data, total=total)


@app.put("/api/generators/{uuid}", response_model=GeneratorUpdateResponse)
def update_generator(uuid: str, request: GeneratorUpdate, db: Session = Depends(get_db)):
    """Update generator information by UUID."""
    generator = db.query(Generator).filter(Generator.uuid == uuid).first()
    
    if not generator:
        raise HTTPException(status_code=404, detail="Generator not found")
    
    # Check if it's system generator and trying to change name
    if generator.id == 1 and request.name and request.name != "SYSTEM":
        raise HTTPException(status_code=400, detail="System generator name cannot be changed")
    
    try:
        # Update fields
        if request.name:
            generator.name = request.name
        if request.description is not None:
            generator.description = request.description
        
        generator.updated_at = datetime.utcnow()
        
        db.commit()
        db.refresh(generator)
        
        return GeneratorUpdateResponse.from_orm(generator)
        
    except Exception as e:
        db.rollback()
        if "Duplicate entry" in str(e):
            raise HTTPException(status_code=400, detail="Generator name already exists")
        raise HTTPException(status_code=500, detail=f"Failed to update generator: {str(e)}")


@app.delete("/api/generators/{uuid}")
def delete_generator(uuid: str, db: Session = Depends(get_db)):
    """Delete a generator permanently by UUID."""
    generator = db.query(Generator).filter(Generator.uuid == uuid).first()
    
    if not generator:
        raise HTTPException(status_code=404, detail="Generator not found")
    
    # Check if it's system generator
    if generator.id == 1:
        raise HTTPException(status_code=400, detail="System generator cannot be deleted")
    
    try:
        db.delete(generator)
        db.commit()
        return {"message": "Generator deleted successfully"}
        
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Failed to delete generator: {str(e)}")


def main():
    """Main application entry point."""
    # Setup logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler('logs/app.log'),
            logging.StreamHandler(sys.stdout)
        ]
    )
    
    parser = argparse.ArgumentParser(description="UUID Generator WebAPI")
    parser.add_argument("--config", default=DEFAULT_CONFIG_FILE, help="Configuration file path")
    args = parser.parse_args()
    
    # Load configuration
    config = load_config(args.config)
    
    # Initialize database
    database_url = config["database"]["url"]
    init_database(database_url)
    
    # Get server configuration
    server_config = config["server"]
    host = server_config.get("host", "0.0.0.0")
    port = server_config.get("port", 8000)
    
    # Start server
    logging.info(f"Starting UUID Generator WebAPI on {host}:{port}")
    uvicorn.run(app, host=host, port=port)


if __name__ == "__main__":
    main()
