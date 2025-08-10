#!/usr/bin/env python3
"""
UUID Generator WebAPI Client Sample
Sample client implementation for the UUID Generator WebAPI service.
"""

import sys
from uuid_client import UuidGeneratorClient


def demo_basic_usage():
    """Demonstrate basic usage of the UUID Generator API."""
    print("=== UUID Generator WebAPI Client Demo ===\n")
    
    # Initialize client
    client = UuidGeneratorClient("http://localhost:8000")
    
    # 1. Generate UUID with system generator
    print("1. Generating UUID with system generator...")
    result = client.generate_uuid()
    if result:
        print(f"   Generated UUID: {result['uuid']}")
        print(f"   Timestamp: {result['timestamp']}")
        print(f"   Generator: {result['generator']['name']}")
    print()
    
    # 2. Create a new generator
    print("2. Creating a new generator...")
    new_generator = client.create_generator(
        name="Demo Generator",
        description="A demo generator for testing"
    )
    if new_generator:
        print(f"   Created generator: {new_generator['name']}")
        print(f"   Generator UUID: {new_generator['uuid']}")
        generator_uuid = new_generator['uuid']
    print()
    
    # 3. Generate UUID with the new generator
    if new_generator:
        print("3. Generating UUID with the new generator...")
        result = client.generate_uuid(generator_uuid)
        if result:
            print(f"   Generated UUID: {result['uuid']}")
            print(f"   Generator: {result['generator']['name']}")
        print()
    
    # 4. List all generators
    print("4. Listing all generators...")
    generators = client.get_generators()
    if generators:
        print(f"   Total generators: {generators['total']}")
        for gen in generators['data']:
            print(f"   - {gen['name']} (UUID: {gen['uuid']})")
    print()
    
    # 5. Get UUID history
    print("5. Getting UUID generation history (last 5)...")
    history = client.get_uuid_history(limit=5)
    if history:
        print(f"   Total UUIDs generated: {history['total']}")
        for record in history['data']:
            print(f"   - {record['uuid']} ({record['generator']['name']}) at {record['timestamp']}")
    print()
    
    # 6. Update generator
    if new_generator:
        print("6. Updating generator description...")
        updated = client.update_generator(
            generator_uuid,
            description="Updated demo generator description"
        )
        if updated:
            print(f"   Updated generator: {updated['name']}")
            print(f"   New description: {updated['description']}")
        print()
    
    # 7. Delete the demo generator
    if new_generator:
        print("7. Deleting the demo generator...")
        deleted = client.delete_generator(generator_uuid)
        if deleted:
            print("   Generator deleted successfully")
        print()


def interactive_mode():
    """Run the client in interactive mode."""
    print("=== UUID Generator WebAPI Interactive Client ===\n")
    
    # Get server URL
    base_url = input("Enter server URL (default: http://localhost:8000): ").strip()
    if not base_url:
        base_url = "http://localhost:8000"
    
    client = UuidGeneratorClient(base_url)
    
    while True:
        print("\nAvailable commands:")
        print("1. Generate UUID")
        print("2. List generators")
        print("3. Create generator")
        print("4. Get UUID history")
        print("5. Update generator")
        print("6. Delete generator")
        print("7. Run demo")
        print("0. Exit")
        
        choice = input("\nEnter your choice (0-7): ").strip()
        
        if choice == "0":
            print("Goodbye!")
            break
        elif choice == "1":
            generator_uuid = input("Generator UUID (press Enter for system generator): ").strip()
            if not generator_uuid:
                generator_uuid = None
            result = client.generate_uuid(generator_uuid)
            if result:
                print(f"Generated UUID: {result['uuid']}")
                print(f"Generator: {result['generator']['name']}")
        
        elif choice == "2":
            limit = input("Limit (default: 10): ").strip()
            limit = int(limit) if limit else 10
            generators = client.get_generators(limit=limit)
            if generators:
                print(f"\nTotal generators: {generators['total']}")
                for gen in generators['data']:
                    print(f"- {gen['name']} (UUID: {gen['uuid']})")
                    if gen['description']:
                        print(f"  Description: {gen['description']}")
        
        elif choice == "3":
            name = input("Generator name: ").strip()
            if name:
                description = input("Description (optional): ").strip()
                description = description if description else None
                result = client.create_generator(name, description)
                if result:
                    print(f"Created generator: {result['name']}")
                    print(f"Generator UUID: {result['uuid']}")
        
        elif choice == "4":
            limit = input("Limit (default: 10): ").strip()
            limit = int(limit) if limit else 10
            history = client.get_uuid_history(limit=limit)
            if history:
                print(f"\nTotal UUIDs: {history['total']}")
                for record in history['data']:
                    print(f"- {record['uuid']} ({record['generator']['name']}) at {record['timestamp']}")
        
        elif choice == "5":
            generator_uuid = input("Generator UUID to update: ").strip()
            if generator_uuid:
                name = input("New name (press Enter to skip): ").strip()
                description = input("New description (press Enter to skip): ").strip()
                name = name if name else None
                description = description if description else None
                if name or description:
                    result = client.update_generator(generator_uuid, name, description)
                    if result:
                        print(f"Updated generator: {result['name']}")
        
        elif choice == "6":
            generator_uuid = input("Generator UUID to delete: ").strip()
            if generator_uuid:
                confirm = input(f"Are you sure you want to delete generator {generator_uuid}? (y/N): ").strip().lower()
                if confirm == 'y':
                    deleted = client.delete_generator(generator_uuid)
                    if deleted:
                        print("Generator deleted successfully")
        
        elif choice == "7":
            demo_basic_usage()
        
        else:
            print("Invalid choice. Please try again.")


def main():
    """Main function."""
    if len(sys.argv) > 1 and sys.argv[1] == "--demo":
        demo_basic_usage()
    else:
        interactive_mode()


if __name__ == "__main__":
    main()
