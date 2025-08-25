from sqlalchemy.orm import Session
from database import SessionLocal
from Models.models import User, Category, Product, ProductVariant
from Controllers.auth import get_password_hash

def seed_database():
    """Seed the database with initial data"""
    db = SessionLocal()
    
    try:
        # Create admin user
        admin_user = db.query(User).filter(User.email == "admin@kabomart.com").first()
        if not admin_user:
            admin_user = User(
                name="Admin User",
                email="admin@kabomart.com",
                phone="+252615123456",
                password_hash=get_password_hash("admin123"),
                role="admin"
            )
            db.add(admin_user)
            print("✅ Admin user created")
        
        # Create test customer
        test_customer = db.query(User).filter(User.email == "customer@test.com").first()
        if not test_customer:
            test_customer = User(
                name="Test Customer",
                email="customer@test.com",
                phone="+252615654321",
                password_hash=get_password_hash("customer123"),
                role="customer"
            )
            db.add(test_customer)
            print("✅ Test customer created")
        
        # Create main categories
        women_category = db.query(Category).filter(Category.slug == "dumarka").first()
        if not women_category:
            women_category = Category(
                name="Dumarka",
                slug="dumarka",
                description="Kabooyin dumarka ah",
                is_active=True
            )
            db.add(women_category)
            print("✅ Women category created")
        
        men_category = db.query(Category).filter(Category.slug == "ragga").first()
        if not men_category:
            men_category = Category(
                name="Ragga",
                slug="ragga",
                description="Kabooyin ragga ah",
                is_active=True
            )
            db.add(men_category)
            print("✅ Men category created")
        
        db.commit()
        
        # Create subcategories for women
        women_subcategories = [
            {
                "name": "Kabo taako leh",
                "slug": "kabo-taako-leh",
                "description": "Kabooyin taako leh dumarka",
                "parent_id": women_category.id
            },
            {
                "name": "Kabo deggan",
                "slug": "kabo-deggan",
                "description": "Kabooyin deggan dumarka",
                "parent_id": women_category.id
            },
            {
                "name": "Kabo buud ah",
                "slug": "kabo-buud-ah",
                "description": "Kabooyin buud ah dumarka",
                "parent_id": women_category.id
            },
            {
                "name": "Maamooyinka",
                "slug": "maamooyinka",
                "description": "Maamooyin dumarka",
                "parent_id": women_category.id
            }
        ]
        
        for subcat_data in women_subcategories:
            existing = db.query(Category).filter(Category.slug == subcat_data["slug"]).first()
            if not existing:
                subcategory = Category(**subcat_data, is_active=True)
                db.add(subcategory)
                print(f"✅ Subcategory '{subcat_data['name']}' created")
        
        # Create subcategories for men
        men_subcategories = [
            {
                "name": "Sandal horigashi",
                "slug": "sandal-horigashi",
                "description": "Sandal horigashi ragga",
                "parent_id": men_category.id
            },
            {
                "name": "Sandal gadaal xir",
                "slug": "sandal-gadaal-xir",
                "description": "Sandal gadaal xir ragga",
                "parent_id": men_category.id
            },
            {
                "name": "Buud sports",
                "slug": "buud-sports",
                "description": "Buud sports ragga",
                "parent_id": men_category.id
            },
            {
                "name": "Kooyo suit",
                "slug": "kooyo-suit",
                "description": "Kooyo suit ragga",
                "parent_id": men_category.id
            }
        ]
        
        for subcat_data in men_subcategories:
            existing = db.query(Category).filter(Category.slug == subcat_data["slug"]).first()
            if not existing:
                subcategory = Category(**subcat_data, is_active=True)
                db.add(subcategory)
                print(f"✅ Subcategory '{subcat_data['name']}' created")
        
        db.commit()
        
        # Get a subcategory for sample products
        women_shoes = db.query(Category).filter(Category.slug == "kabo-taako-leh").first()
        men_shoes = db.query(Category).filter(Category.slug == "sandal-horigashi").first()
        
        # Create sample products
        if women_shoes:
            women_product = db.query(Product).filter(Product.slug == "kabo-taako-leh-cas").first()
            if not women_product:
                women_product = Product(
                    title="Kabo Taako Leh Cas",
                    slug="kabo-taako-leh-cas",
                    description="Kabo taako leh oo cas ah, qurxoon oo haboon dumarka",
                    category_id=women_shoes.id,
                    brand="KaboMart",
                    tags=["cas", "taako", "dumarka", "qurxoon"],
                    images=["https://via.placeholder.com/400x400/ff0000/ffffff?text=Women+Shoe+1"],
                    is_active=True
                )
                db.add(women_product)
                db.flush()  # Get the product ID
                
                # Create variants
                variants = [
                    {"size": "36", "color": "Cas", "price": 25.0, "stock": 10},
                    {"size": "37", "color": "Cas", "price": 25.0, "stock": 15},
                    {"size": "38", "color": "Cas", "price": 25.0, "stock": 12},
                    {"size": "39", "color": "Cas", "price": 25.0, "stock": 8},
                ]
                
                for i, variant_data in enumerate(variants):
                    variant = ProductVariant(
                        product_id=women_product.id,
                        sku=f"WTK-CAS-{variant_data['size']}",
                        size=variant_data["size"],
                        color=variant_data["color"],
                        price=variant_data["price"],
                        stock=variant_data["stock"]
                    )
                    db.add(variant)
                
                print("✅ Sample women's product created")
        
        if men_shoes:
            men_product = db.query(Product).filter(Product.slug == "sandal-horigashi-madow").first()
            if not men_product:
                men_product = Product(
                    title="Sandal Horigashi Madow",
                    slug="sandal-horigashi-madow",
                    description="Sandal horigashi oo madow ah, haboon ragga",
                    category_id=men_shoes.id,
                    brand="KaboMart",
                    tags=["madow", "sandal", "ragga", "horigashi"],
                    images=["https://via.placeholder.com/400x400/000000/ffffff?text=Men+Sandal+1"],
                    is_active=True
                )
                db.add(men_product)
                db.flush()  # Get the product ID
                
                # Create variants
                variants = [
                    {"size": "40", "color": "Madow", "price": 30.0, "stock": 10},
                    {"size": "41", "color": "Madow", "price": 30.0, "stock": 15},
                    {"size": "42", "color": "Madow", "price": 30.0, "stock": 12},
                    {"size": "43", "color": "Madow", "price": 30.0, "stock": 8},
                ]
                
                for i, variant_data in enumerate(variants):
                    variant = ProductVariant(
                        product_id=men_product.id,
                        sku=f"SHM-MAD-{variant_data['size']}",
                        size=variant_data["size"],
                        color=variant_data["color"],
                        price=variant_data["price"],
                        stock=variant_data["stock"]
                    )
                    db.add(variant)
                
                print("✅ Sample men's product created")
        
        db.commit()
        print("🎉 Database seeding completed successfully!")
        
    except Exception as e:
        print(f"❌ Error seeding database: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    seed_database()
