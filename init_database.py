"""
Database initialization script for Digital Farm Management Portal
This script creates all necessary collections and indexes
"""

from pymongo import MongoClient
from pymongo.errors import CollectionInvalid
import os
from dotenv import load_dotenv
from datetime import datetime

# Load environment variables
load_dotenv()

def initialize_database():
    """Initialize MongoDB database with collections and indexes"""
    
    # Connect to MongoDB
    MONGODB_URI = os.getenv('MONGODB_URI')
    if not MONGODB_URI:
        print("❌ MONGODB_URI not found in .env file")
        return False
    
    try:
        client = MongoClient(MONGODB_URI, serverSelectionTimeoutMS=10000)
        db = client.farm_management
        
        print("🚀 Initializing Digital Farm Management Database...")
        print(f"📍 Connected to cluster: {client.address}")
        
        # Test connection
        client.server_info()
        print("✅ MongoDB connection successful!")
        
        # Create collections with validation schemas
        collections_created = []
        
        # 1. Users Collection
        try:
            users_validator = {
                "$jsonSchema": {
                    "bsonType": "object",
                    "required": ["name", "email", "password", "created_at"],
                    "properties": {
                        "name": {
                            "bsonType": "string",
                            "description": "User's full name - required"
                        },
                        "email": {
                            "bsonType": "string",
                            "pattern": "^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$",
                            "description": "User's email address - required and must be valid email format"
                        },
                        "password": {
                            "bsonType": "string",
                            "description": "Hashed password - required"
                        },
                        "location": {
                            "bsonType": "string",
                            "description": "User's location"
                        },
                        "farm_details": {
                            "bsonType": "string",
                            "description": "Details about user's farm"
                        },
                        "created_at": {
                            "bsonType": "date",
                            "description": "Account creation timestamp - required"
                        },
                        "updated_at": {
                            "bsonType": "date",
                            "description": "Last update timestamp"
                        }
                    }
                }
            }
            
            db.create_collection("users", validator=users_validator)
            collections_created.append("users")
            print("✅ Created 'users' collection with validation schema")
        except CollectionInvalid:
            print("ℹ️  'users' collection already exists")
        
        # Create indexes for users collection
        db.users.create_index("email", unique=True)
        db.users.create_index("created_at")
        print("✅ Created indexes for 'users' collection")
        
        # 2. Animals Collection
        try:
            animals_validator = {
                "$jsonSchema": {
                    "bsonType": "object",
                    "required": ["animal_id", "type", "breed", "age", "owner_id", "created_at"],
                    "properties": {
                        "animal_id": {
                            "bsonType": "string",
                            "description": "Unique animal identifier - required"
                        },
                        "type": {
                            "bsonType": "string",
                            "enum": ["pig", "poultry"],
                            "description": "Animal type - must be 'pig' or 'poultry'"
                        },
                        "breed": {
                            "bsonType": "string",
                            "description": "Animal breed - required"
                        },
                        "age": {
                            "bsonType": "int",
                            "minimum": 0,
                            "maximum": 300,
                            "description": "Animal age in months - required, 0-300"
                        },
                        "last_vaccination_date": {
                            "bsonType": ["date", "null"],
                            "description": "Date of last vaccination"
                        },
                        "existing_diseases": {
                            "bsonType": "string",
                            "description": "Known health conditions or diseases"
                        },
                        "owner_id": {
                            "bsonType": "objectId",
                            "description": "Reference to user who owns this animal - required"
                        },
                        "qr_code": {
                            "bsonType": "string",
                            "description": "Base64 encoded QR code image"
                        },
                        "created_at": {
                            "bsonType": "date",
                            "description": "Record creation timestamp - required"
                        },
                        "updated_at": {
                            "bsonType": "date",
                            "description": "Last update timestamp"
                        }
                    }
                }
            }
            
            db.create_collection("animals", validator=animals_validator)
            collections_created.append("animals")
            print("✅ Created 'animals' collection with validation schema")
        except CollectionInvalid:
            print("ℹ️  'animals' collection already exists")
        
        # Create indexes for animals collection
        db.animals.create_index("animal_id", unique=True)
        db.animals.create_index("owner_id")
        db.animals.create_index("type")
        db.animals.create_index("created_at")
        db.animals.create_index([("owner_id", 1), ("animal_id", 1)])
        print("✅ Created indexes for 'animals' collection")
        
        # 3. Health Records Collection (for future use)
        try:
            health_records_validator = {
                "$jsonSchema": {
                    "bsonType": "object",
                    "required": ["animal_id", "record_type", "date", "created_at"],
                    "properties": {
                        "animal_id": {
                            "bsonType": "objectId",
                            "description": "Reference to animal - required"
                        },
                        "record_type": {
                            "bsonType": "string",
                            "enum": ["vaccination", "medication", "health_check", "treatment"],
                            "description": "Type of health record"
                        },
                        "date": {
                            "bsonType": "date",
                            "description": "Date of health record - required"
                        },
                        "description": {
                            "bsonType": "string",
                            "description": "Details of the health record"
                        },
                        "veterinarian": {
                            "bsonType": "string",
                            "description": "Name of veterinarian"
                        },
                        "cost": {
                            "bsonType": ["double", "null"],
                            "minimum": 0,
                            "description": "Cost of treatment/vaccination"
                        },
                        "created_at": {
                            "bsonType": "date",
                            "description": "Record creation timestamp - required"
                        }
                    }
                }
            }
            
            db.create_collection("health_records", validator=health_records_validator)
            collections_created.append("health_records")
            print("✅ Created 'health_records' collection with validation schema")
        except CollectionInvalid:
            print("ℹ️  'health_records' collection already exists")
        
        # Create indexes for health_records collection
        db.health_records.create_index("animal_id")
        db.health_records.create_index("date")
        db.health_records.create_index("record_type")
        print("✅ Created indexes for 'health_records' collection")
        
        # 4. Farm Settings Collection (for app configuration)
        try:
            farm_settings_validator = {
                "$jsonSchema": {
                    "bsonType": "object",
                    "required": ["user_id", "setting_key", "created_at"],
                    "properties": {
                        "user_id": {
                            "bsonType": "objectId",
                            "description": "Reference to user - required"
                        },
                        "setting_key": {
                            "bsonType": "string",
                            "description": "Setting key name - required"
                        },
                        "setting_value": {
                            "bsonType": "string",
                            "description": "Setting value"
                        },
                        "created_at": {
                            "bsonType": "date",
                            "description": "Setting creation timestamp - required"
                        },
                        "updated_at": {
                            "bsonType": "date",
                            "description": "Last update timestamp"
                        }
                    }
                }
            }
            
            db.create_collection("farm_settings", validator=farm_settings_validator)
            collections_created.append("farm_settings")
            print("✅ Created 'farm_settings' collection with validation schema")
        except CollectionInvalid:
            print("ℹ️  'farm_settings' collection already exists")
        
        # Create indexes for farm_settings collection
        db.farm_settings.create_index([("user_id", 1), ("setting_key", 1)], unique=True)
        print("✅ Created indexes for 'farm_settings' collection")
        
        # 5. Activity Log Collection (for tracking user actions)
        try:
            activity_log_validator = {
                "$jsonSchema": {
                    "bsonType": "object",
                    "required": ["user_id", "action", "timestamp"],
                    "properties": {
                        "user_id": {
                            "bsonType": "objectId",
                            "description": "Reference to user - required"
                        },
                        "action": {
                            "bsonType": "string",
                            "description": "Action performed - required"
                        },
                        "details": {
                            "bsonType": "object",
                            "description": "Additional action details"
                        },
                        "ip_address": {
                            "bsonType": "string",
                            "description": "User's IP address"
                        },
                        "timestamp": {
                            "bsonType": "date",
                            "description": "Action timestamp - required"
                        }
                    }
                }
            }
            
            db.create_collection("activity_log", validator=activity_log_validator)
            collections_created.append("activity_log")
            print("✅ Created 'activity_log' collection with validation schema")
        except CollectionInvalid:
            print("ℹ️  'activity_log' collection already exists")
        
        # Create indexes for activity_log collection
        db.activity_log.create_index("user_id")
        db.activity_log.create_index("timestamp")
        db.activity_log.create_index([("user_id", 1), ("timestamp", -1)])
        print("✅ Created indexes for 'activity_log' collection")
        
        # Display database statistics
        print("\n📊 Database Statistics:")
        print(f"Database Name: farm_management")
        print(f"Collections Created: {len(collections_created)}")
        for collection in collections_created:
            count = db[collection].count_documents({})
            print(f"  • {collection}: {count} documents")
        
        # Display all collections in database
        all_collections = db.list_collection_names()
        print(f"\n📁 All Collections in Database:")
        for i, collection in enumerate(all_collections, 1):
            print(f"  {i}. {collection}")
        
        print(f"\n🎉 Database initialization completed successfully!")
        print(f"✅ Your Digital Farm Management database is ready!")
        
        return True
        
    except Exception as e:
        print(f"❌ Database initialization failed: {e}")
        return False

if __name__ == "__main__":
    success = initialize_database()
    if success:
        print("\n🚀 You can now start using the application!")
        print("🌐 Run: python app.py")
    else:
        print("\n❌ Please check your MongoDB connection and try again.")
