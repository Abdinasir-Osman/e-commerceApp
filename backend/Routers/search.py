from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import and_, or_, func, desc
from typing import List, Optional
from database import get_db
from Models.models import Product, ProductVariant, Category, Review
from Schemas.schemas import ProductResponse, ProductFilter
from Controllers.auth import get_current_active_user, get_current_admin_user

router = APIRouter(prefix="/search", tags=["Search"])

@router.get("/products", response_model=List[ProductResponse])
async def search_products(
    q: Optional[str] = Query(None, description="Search query"),
    category_id: Optional[int] = Query(None, description="Category ID filter"),
    min_price: Optional[float] = Query(None, description="Minimum price"),
    max_price: Optional[float] = Query(None, description="Maximum price"),
    size: Optional[str] = Query(None, description="Size filter"),
    color: Optional[str] = Query(None, description="Color filter"),
    brand: Optional[str] = Query(None, description="Brand filter"),
    in_stock: Optional[bool] = Query(None, description="In stock only"),
    sort_by: Optional[str] = Query("newest", description="Sort by: newest, price_low, price_high, rating, popular"),
    page: int = Query(1, ge=1, description="Page number"),
    limit: int = Query(20, ge=1, le=100, description="Items per page"),
    db: Session = Depends(get_db)
):
    """Advanced product search with filters"""
    
    # Base query
    query = db.query(Product).options(joinedload(Product.category), joinedload(Product.variants))
    
    # Search query
    if q:
        search_term = f"%{q}%"
        query = query.filter(
            or_(
                Product.title.ilike(search_term),
                Product.description.ilike(search_term),
                Product.brand.ilike(search_term),
                Product.tags.any(lambda tag: tag.ilike(search_term))
            )
        )
    
    # Category filter
    if category_id:
        query = query.filter(Product.category_id == category_id)
    
    # Price filter
    if min_price is not None or max_price is not None:
        if min_price is not None and max_price is not None:
            query = query.filter(
                Product.variants.any(
                    and_(
                        ProductVariant.price >= min_price,
                        ProductVariant.price <= max_price
                    )
                )
            )
        elif min_price is not None:
            query = query.filter(
                Product.variants.any(ProductVariant.price >= min_price)
            )
        elif max_price is not None:
            query = query.filter(
                Product.variants.any(ProductVariant.price <= max_price)
            )
    
    # Size filter
    if size:
        query = query.filter(
            Product.variants.any(ProductVariant.size == size)
        )
    
    # Color filter
    if color:
        query = query.filter(
            Product.variants.any(ProductVariant.color.ilike(f"%{color}%"))
        )
    
    # Brand filter
    if brand:
        query = query.filter(Product.brand.ilike(f"%{brand}%"))
    
    # Stock filter
    if in_stock:
        query = query.filter(
            Product.variants.any(ProductVariant.stock > 0)
        )
    
    # Only active products
    query = query.filter(Product.is_active == True)
    
    # Sorting
    if sort_by == "price_low":
        query = query.order_by(Product.variants.any().price.asc())
    elif sort_by == "price_high":
        query = query.order_by(Product.variants.any().price.desc())
    elif sort_by == "rating":
        query = query.order_by(desc(Product.rating_avg))
    elif sort_by == "popular":
        query = query.order_by(desc(Product.rating_count))
    else:  # newest
        query = query.order_by(desc(Product.created_at))
    
    # Pagination
    offset = (page - 1) * limit
    products = query.offset(offset).limit(limit).all()
    
    return products

@router.get("/categories", response_model=List[dict])
async def search_categories(
    q: Optional[str] = Query(None, description="Search query"),
    parent_id: Optional[int] = Query(None, description="Parent category ID"),
    db: Session = Depends(get_db)
):
    """Search categories"""
    
    query = db.query(Category)
    
    if q:
        search_term = f"%{q}%"
        query = query.filter(
            or_(
                Category.name.ilike(search_term),
                Category.description.ilike(search_term)
            )
        )
    
    if parent_id is not None:
        query = query.filter(Category.parent_id == parent_id)
    
    query = query.filter(Category.is_active == True)
    categories = query.all()
    
    return [
        {
            "id": cat.id,
            "name": cat.name,
            "slug": cat.slug,
            "description": cat.description,
            "parent_id": cat.parent_id,
            "product_count": len(cat.products)
        }
        for cat in categories
    ]

@router.get("/suggestions")
async def get_search_suggestions(
    q: str = Query(..., min_length=2, description="Search query"),
    db: Session = Depends(get_db)
):
    """Get search suggestions based on query"""
    
    search_term = f"%{q}%"
    
    # Product suggestions
    products = db.query(Product).filter(
        or_(
            Product.title.ilike(search_term),
            Product.brand.ilike(search_term)
        )
    ).limit(5).all()
    
    # Category suggestions
    categories = db.query(Category).filter(
        Category.name.ilike(search_term)
    ).limit(3).all()
    
    # Brand suggestions
    brands = db.query(Product.brand).filter(
        Product.brand.ilike(search_term)
    ).distinct().limit(3).all()
    
    return {
        "products": [{"title": p.title, "slug": p.slug} for p in products],
        "categories": [{"name": c.name, "slug": c.slug} for c in categories],
        "brands": [brand[0] for brand in brands]
    }

@router.get("/filters")
async def get_available_filters(
    category_id: Optional[int] = Query(None, description="Category ID"),
    db: Session = Depends(get_db)
):
    """Get available filters for products"""
    
    query = db.query(Product).filter(Product.is_active == True)
    
    if category_id:
        query = query.filter(Product.category_id == category_id)
    
    # Get all variants for the filtered products
    products = query.all()
    product_ids = [p.id for p in products]
    
    if not product_ids:
        return {
            "sizes": [],
            "colors": [],
            "brands": [],
            "price_range": {"min": 0, "max": 0}
        }
    
    # Get unique sizes
    sizes = db.query(ProductVariant.size).filter(
        ProductVariant.product_id.in_(product_ids)
    ).distinct().all()
    
    # Get unique colors
    colors = db.query(ProductVariant.color).filter(
        ProductVariant.product_id.in_(product_ids)
    ).distinct().all()
    
    # Get unique brands
    brands = db.query(Product.brand).filter(
        Product.id.in_(product_ids)
    ).distinct().all()
    
    # Get price range
    price_stats = db.query(
        func.min(ProductVariant.price),
        func.max(ProductVariant.price)
    ).filter(
        ProductVariant.product_id.in_(product_ids)
    ).first()
    
    return {
        "sizes": [size[0] for size in sizes if size[0]],
        "colors": [color[0] for color in colors if color[0]],
        "brands": [brand[0] for brand in brands if brand[0]],
        "price_range": {
            "min": float(price_stats[0]) if price_stats[0] else 0,
            "max": float(price_stats[1]) if price_stats[1] else 0
        }
    }


