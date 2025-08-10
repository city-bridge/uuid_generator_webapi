#!/usr/bin/env python3
"""
UUID Generator WebAPI Client Library
Client library for the UUID Generator WebAPI service.
"""

import requests
from typing import Dict, List, Optional


class UuidGeneratorClient:
    """Client for UUID Generator WebAPI."""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        """
        Initialize the client.
        
        Args:
            base_url: Base URL of the UUID Generator WebAPI service
        """
        self.base_url = base_url.rstrip('/')
        self.session = requests.Session()
    
    def generate_uuid(self, generator_uuid: Optional[str] = None) -> Dict:
        """
        Generate a new UUID.
        
        Args:
            generator_uuid: UUID of the generator to use (optional, uses system generator if not provided)
            
        Returns:
            Dict containing the generated UUID and metadata
        """
        url = f"{self.base_url}/api/uuid/generate"
        
        payload = {}
        if generator_uuid:
            payload["generator_uuid"] = generator_uuid
        
        try:
            response = self.session.post(url, json=payload)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Error generating UUID: {e}")
            return None
    
    def get_uuid_history(self, limit: int = 10, offset: int = 0, 
                        generator_id: Optional[int] = None, 
                        generator_uuid: Optional[str] = None) -> Dict:
        """
        Get UUID generation history.
        
        Args:
            limit: Maximum number of records to return
            offset: Number of records to skip
            generator_id: Filter by generator ID
            generator_uuid: Filter by generator UUID
            
        Returns:
            Dict containing history data and total count
        """
        url = f"{self.base_url}/api/uuid/history"
        
        params = {
            "limit": limit,
            "offset": offset
        }
        
        if generator_id:
            params["generator_id"] = generator_id
        if generator_uuid:
            params["generator_uuid"] = generator_uuid
        
        try:
            response = self.session.get(url, params=params)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Error getting UUID history: {e}")
            return None
    
    def create_generator(self, name: str, description: Optional[str] = None) -> Dict:
        """
        Create a new generator.
        
        Args:
            name: Name of the generator
            description: Description of the generator (optional)
            
        Returns:
            Dict containing the created generator information
        """
        url = f"{self.base_url}/api/generators"
        
        payload = {"name": name}
        if description:
            payload["description"] = description
        
        try:
            response = self.session.post(url, json=payload)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Error creating generator: {e}")
            return None
    
    def get_generators(self, limit: int = 10, offset: int = 0) -> Dict:
        """
        Get list of generators.
        
        Args:
            limit: Maximum number of generators to return
            offset: Number of generators to skip
            
        Returns:
            Dict containing generators data and total count
        """
        url = f"{self.base_url}/api/generators"
        
        params = {
            "limit": limit,
            "offset": offset
        }
        
        try:
            response = self.session.get(url, params=params)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Error getting generators: {e}")
            return None
    
    def update_generator(self, generator_uuid: str, name: Optional[str] = None, 
                        description: Optional[str] = None) -> Dict:
        """
        Update a generator.
        
        Args:
            generator_uuid: UUID of the generator to update
            name: New name for the generator (optional)
            description: New description for the generator (optional)
            
        Returns:
            Dict containing the updated generator information
        """
        url = f"{self.base_url}/api/generators/{generator_uuid}"
        
        payload = {}
        if name:
            payload["name"] = name
        if description is not None:
            payload["description"] = description
        
        try:
            response = self.session.put(url, json=payload)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Error updating generator: {e}")
            return None
    
    def delete_generator(self, generator_uuid: str) -> bool:
        """
        Delete a generator.
        
        Args:
            generator_uuid: UUID of the generator to delete
            
        Returns:
            True if deletion was successful, False otherwise
        """
        url = f"{self.base_url}/api/generators/{generator_uuid}"
        
        try:
            response = self.session.delete(url)
            response.raise_for_status()
            return True
        except requests.exceptions.RequestException as e:
            print(f"Error deleting generator: {e}")
            return False
