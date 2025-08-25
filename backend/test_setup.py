#!/usr/bin/env python3
"""
Test script to verify KaboMart backend setup
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from database import engine, get_db
from Models.models import Base
from config import settings
from seed_data import seed_database

def test_database_connection():
    """Test database connection"""
    try:
        # Test connection
        with engine.connect() as connection:
            print("✅ Database connection successful!")
            return True
    except Exception as e:
        print(f"❌ Database connection failed: {e}")
        return False

def test_database_tables():
    """Test database tables creation"""
    try:
        # Create tables
        Base.metadata.create_all(bind=engine)
        print("✅ Database tables created successfully!")
        return True
    except Exception as e:
        print(f"❌ Database tables creation failed: {e}")
        return False

def test_seed_data():
    """Test seeding initial data"""
    try:
        seed_database()
        print("✅ Seed data created successfully!")
        return True
    except Exception as e:
        print(f"❌ Seed data creation failed: {e}")
        return False

def main():
    """Main test function"""
    print("🚀 Testing KaboMart Backend Setup...")
    print(f"📊 Database URL: {settings.database_url}")
    print(f"🔧 Debug Mode: {settings.debug}")
    print(f"📁 Upload Directory: {settings.upload_dir}")
    print("-" * 50)
    
    # Test database connection
    if not test_database_connection():
        return False
    
    # Test database tables
    if not test_database_tables():
        return False
    
    # Test seed data
    if not test_seed_data():
        return False
    
    print("-" * 50)
    print("🎉 All tests passed! Backend is ready to run.")
    print("\n📋 Next steps:")
    print("1. Run: uvicorn main:app --reload")
    print("2. Access API docs at: http://localhost:8000/docs")
    print("3. Default admin user: admin@kabomart.com / admin123")
    print("4. Default customer: customer@kabomart.com / customer123")
    
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
