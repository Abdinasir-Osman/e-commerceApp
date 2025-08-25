import re
import uuid
from datetime import datetime
from typing import List
from sqlalchemy.orm import Session
from Models.models import Product, Category

def generate_slug(text: str) -> str:
    """Generate a URL-friendly slug from text"""
    # Convert to lowercase and replace spaces with hyphens
    slug = re.sub(r'[^\w\s-]', '', text.lower())
    slug = re.sub(r'[-\s]+', '-', slug)
    return slug.strip('-')

def generate_unique_slug(text: str, model_class, db: Session, exclude_id: int = None) -> str:
    """Generate a unique slug for a model"""
    base_slug = generate_slug(text)
    slug = base_slug
    counter = 1
    
    while True:
        query = db.query(model_class).filter(model_class.slug == slug)
        if exclude_id:
            query = query.filter(model_class.id != exclude_id)
        
        if not query.first():
            break
        
        slug = f"{base_slug}-{counter}"
        counter += 1
    
    return slug

def generate_order_number() -> str:
    """Generate a unique order number"""
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
    unique_id = str(uuid.uuid4())[:8]
    return f"KM{timestamp}{unique_id}"

def calculate_shipping_fee(region: str, district: str = None) -> float:
    """Calculate shipping fee based on region and district"""
    # Banaadir (Mogadishu) - flat fee
    if region.lower() in ["banaadir", "mogadishu", "muqdisho"]:
        return 5.0  # $5 flat fee for Mogadishu
    
    # Other regions - distance-based (simplified)
    # In a real implementation, you would have a proper distance calculation
    return 10.0  # $10 for other regions

def validate_phone_number(phone: str) -> bool:
    """Validate Somali phone number format"""
    # Remove spaces and special characters
    phone = re.sub(r'[\s\-\(\)]', '', phone)
    
    # Somali phone number patterns
    patterns = [
        r'^\+252[0-9]{8}$',  # International format
        r'^252[0-9]{8}$',    # Without +
        r'^0[0-9]{8}$',      # Local format
    ]
    
    return any(re.match(pattern, phone) for pattern in patterns)

def format_phone_number(phone: str) -> str:
    """Format phone number to international format"""
    # Remove spaces and special characters
    phone = re.sub(r'[\s\-\(\)]', '', phone)
    
    # Convert to international format
    if phone.startswith('0'):
        phone = '+252' + phone[1:]
    elif phone.startswith('252'):
        phone = '+' + phone
    elif not phone.startswith('+252'):
        phone = '+252' + phone
    
    return phone

def get_product_variants_summary(variants: List) -> dict:
    """Get a summary of product variants for display"""
    if not variants:
        return {
            "min_price": 0,
            "max_price": 0,
            "available_sizes": [],
            "available_colors": [],
            "in_stock": False
        }
    
    prices = [v.price for v in variants if v.price]
    sale_prices = [v.sale_price for v in variants if v.sale_price]
    
    all_prices = prices + sale_prices
    
    return {
        "min_price": min(all_prices) if all_prices else 0,
        "max_price": max(all_prices) if all_prices else 0,
        "available_sizes": list(set(v.size for v in variants if v.stock > 0)),
        "available_colors": list(set(v.color for v in variants if v.stock > 0)),
        "in_stock": any(v.stock > 0 for v in variants)
    }

def truncate_text(text: str, max_length: int = 100) -> str:
    """Truncate text to specified length"""
    if len(text) <= max_length:
        return text
    return text[:max_length].rsplit(' ', 1)[0] + '...'

def calculate_discount_percentage(original_price: float, sale_price: float) -> int:
    """Calculate discount percentage"""
    if original_price <= 0 or sale_price >= original_price:
        return 0
    return int(((original_price - sale_price) / original_price) * 100)

def get_stock_status(stock: int) -> str:
    """Get stock status based on quantity"""
    if stock <= 0:
        return "out_of_stock"
    elif stock <= 5:
        return "low_stock"
    else:
        return "in_stock"

def validate_image_url(url: str) -> bool:
    """Validate if URL is a valid image URL"""
    image_extensions = ['.jpg', '.jpeg', '.png', '.gif', '.webp']
    return any(url.lower().endswith(ext) for ext in image_extensions)

def sanitize_filename(filename: str) -> str:
    """Sanitize filename for safe storage"""
    # Remove or replace unsafe characters
    filename = re.sub(r'[^\w\-_\.]', '_', filename)
    return filename

def format_currency(amount: float, currency: str = "USD") -> str:
    """Format currency for display"""
    if currency == "USD":
        return f"${amount:.2f}"
    elif currency == "SOS":
        return f"S{amount:,.0f}"
    else:
        return f"{amount:.2f} {currency}"
