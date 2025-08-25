#!/usr/bin/env python3
"""
Script to add sample products to the database for testing
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from database import SessionLocal
from Models.models import Product, Category
from Utilities.utils import generate_unique_slug

def add_sample_products():
    db = SessionLocal()
    
    try:
        # Get categories
        categories = db.query(Category).filter(Category.is_active == True).all()
        print(f"Found {len(categories)} categories")
        
        if not categories:
            print("No categories found. Please add categories first.")
            return
        
        # Sample products data
        sample_products = [
            {
                "title": "Nike Air Max 270",
                "description": "Comfortable running shoes with Air Max technology",
                "brand": "Nike",
                "category_id": 1,  # Assuming 1 is the first category
                "tags": ["running", "sports", "comfortable"],
                "images": ["https://example.com/nike-air-max-270-1.jpg", "https://example.com/nike-air-max-270-2.jpg"],
                "main_image": "https://example.com/nike-air-max-270-1.jpg",
                "min_price": 120.00,
                "max_price": 150.00,
                "rating_avg": 4.5,
                "rating_count": 125,
                "is_active": True
            },
            {
                "title": "Adidas Ultraboost 22",
                "description": "Premium running shoes with Boost technology",
                "brand": "Adidas",
                "category_id": 1,
                "tags": ["running", "premium", "boost"],
                "images": ["https://example.com/adidas-ultraboost-1.jpg", "https://example.com/adidas-ultraboost-2.jpg"],
                "main_image": "https://example.com/adidas-ultraboost-1.jpg",
                "min_price": 180.00,
                "max_price": 220.00,
                "rating_avg": 4.8,
                "rating_count": 89,
                "is_active": True
            },
            {
                "title": "Puma RS-X",
                "description": "Retro-inspired sneakers with bold design",
                "brand": "Puma",
                "category_id": 2,  # Assuming 2 is another category
                "tags": ["retro", "casual", "stylish"],
                "images": ["https://example.com/puma-rsx-1.jpg", "https://example.com/puma-rsx-2.jpg"],
                "main_image": "https://example.com/puma-rsx-1.jpg",
                "min_price": 90.00,
                "max_price": 110.00,
                "rating_avg": 4.3,
                "rating_count": 67,
                "is_active": True
            },
            {
                "title": "Converse Chuck Taylor",
                "description": "Classic canvas sneakers for everyday wear",
                "brand": "Converse",
                "category_id": 2,
                "tags": ["classic", "canvas", "casual"],
                "images": ["https://example.com/converse-chuck-1.jpg", "https://example.com/converse-chuck-2.jpg"],
                "main_image": "https://example.com/converse-chuck-1.jpg",
                "min_price": 55.00,
                "max_price": 75.00,
                "rating_avg": 4.6,
                "rating_count": 234,
                "is_active": True
            },
            {
                "title": "Vans Old Skool",
                "description": "Iconic skate shoes with side stripe",
                "brand": "Vans",
                "category_id": 2,
                "tags": ["skate", "iconic", "casual"],
                "images": ["https://example.com/vans-old-skool-1.jpg", "https://example.com/vans-old-skool-2.jpg"],
                "main_image": "https://example.com/vans-old-skool-1.jpg",
                "min_price": 60.00,
                "max_price": 80.00,
                "rating_avg": 4.4,
                "rating_count": 156,
                "is_active": True
            }
        ]
        
        # Add products
        for product_data in sample_products:
            # Check if product already exists
            existing_product = db.query(Product).filter(Product.title == product_data["title"]).first()
            if existing_product:
                print(f"Product '{product_data['title']}' already exists, skipping...")
                continue
            
            # Generate slug
            slug = generate_unique_slug(db, Product, product_data["title"])
            
            # Create product
            product = Product(
                title=product_data["title"],
                slug=slug,
                description=product_data["description"],
                category_id=product_data["category_id"],
                brand=product_data["brand"],
                tags=product_data["tags"],
                images=product_data["images"],
                main_image=product_data["main_image"],
                min_price=product_data["min_price"],
                max_price=product_data["max_price"],
                rating_avg=product_data["rating_avg"],
                rating_count=product_data["rating_count"],
                is_active=product_data["is_active"]
            )
            
            db.add(product)
            print(f"Added product: {product_data['title']}")
        
        db.commit()
        print("Sample products added successfully!")
        
    except Exception as e:
        print(f"Error adding sample products: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    add_sample_products()


