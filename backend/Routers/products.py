from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import and_, or_, func
from typing import List, Optional
from database import get_db
from Models.models import Product, ProductVariant, Category, Review
from Schemas.schemas import (
    ProductCreate, ProductUpdate, ProductResponse,
    ProductVariantCreate, ProductVariantUpdate, ProductVariantResponse,
    ProductFilter
)
from Controllers.auth import get_current_admin_user, get_current_active_user
from Utilities.utils import generate_unique_slug, get_product_variants_summary
from Models.models import User

router = APIRouter(prefix="/products", tags=["Products"])

@router.get("/", response_model=List[ProductResponse])
def get_products(
    category_id: Optional[int] = Query(None),
    brand: Optional[str] = Query(None),
    min_price: Optional[float] = Query(None),
    max_price: Optional[float] = Query(None),
    size: Optional[str] = Query(None),
    color: Optional[str] = Query(None),
    tags: Optional[str] = Query(None),
    in_stock: Optional[bool] = Query(None),
    sort_by: Optional[str] = Query("newest"),
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """Get products with filtering and pagination"""
    query = db.query(Product).filter(Product.is_active == True)
    
    # Apply filters
    if category_id:
        query = query.filter(Product.category_id == category_id)
    
    if brand:
        query = query.filter(Product.brand == brand)
    
    if tags:
        tag_list = [tag.strip() for tag in tags.split(",")]
        for tag in tag_list:
            query = query.filter(Product.tags.contains([tag]))
    
    # Apply sorting
    if sort_by == "price_low":
        query = query.order_by(Product.rating_avg.asc())
    elif sort_by == "price_high":
        query = query.order_by(Product.rating_avg.desc())
    elif sort_by == "rating":
        query = query.order_by(Product.rating_avg.desc())
    elif sort_by == "popular":
        query = query.order_by(Product.rating_count.desc())
    else:  # newest
        query = query.order_by(Product.created_at.desc())
    
    # Apply pagination
    offset = (page - 1) * limit
    products = query.offset(offset).limit(limit).all()
    
    return products

@router.get("/search", response_model=List[ProductResponse])
def search_products(
    q: str = Query(...),
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """Search products by title, description, or brand"""
    search_term = f"%{q}%"
    query = db.query(Product).filter(
        and_(
            Product.is_active == True,
            or_(
                Product.title.ilike(search_term),
                Product.description.ilike(search_term),
                Product.brand.ilike(search_term)
            )
        )
    )
    
    offset = (page - 1) * limit
    products = query.offset(offset).limit(limit).all()
    
    return products

@router.get("/{product_id}", response_model=ProductResponse)
def get_product(product_id: int, db: Session = Depends(get_db)):
    """Get a specific product by ID"""
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product

@router.get("/slug/{slug}", response_model=ProductResponse)
def get_product_by_slug(slug: str, db: Session = Depends(get_db)):
    """Get a specific product by slug"""
    product = db.query(Product).filter(Product.slug == slug).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product

@router.post("/", response_model=ProductResponse)
def create_product(
    product_data: ProductCreate,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """Create a new product (admin only)"""
    # Generate unique slug
    slug = generate_unique_slug(db, Product, product_data.title)
    
    product = Product(
        title=product_data.title,
        slug=slug,
        description=product_data.description,
        category_id=product_data.category_id,
        brand=product_data.brand,
        tags=product_data.tags,
        images=product_data.images,
        is_active=product_data.is_active
    )
    
    db.add(product)
    db.commit()
    db.refresh(product)
    return product

@router.put("/{product_id}", response_model=ProductResponse)
def update_product(
    product_id: int,
    product_data: ProductUpdate,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """Update a product (admin only)"""
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    # Update fields
    if product_data.title is not None:
        product.title = product_data.title
        product.slug = generate_unique_slug(db, Product, product_data.title, exclude_id=product_id)
    
    if product_data.description is not None:
        product.description = product_data.description
    
    if product_data.category_id is not None:
        product.category_id = product_data.category_id
    
    if product_data.brand is not None:
        product.brand = product_data.brand
    
    if product_data.tags is not None:
        product.tags = product_data.tags
    
    if product_data.images is not None:
        product.images = product_data.images
    
    if product_data.is_active is not None:
        product.is_active = product_data.is_active
    
    db.commit()
    db.refresh(product)
    return product

@router.delete("/{product_id}")
def delete_product(
    product_id: int,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """Delete a product (admin only)"""
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    db.delete(product)
    db.commit()
    return {"message": "Product deleted successfully"}

@router.post("/{product_id}/variants", response_model=ProductVariantResponse)
def create_product_variant(
    product_id: int,
    variant_data: ProductVariantCreate,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """Create a new product variant (admin only)"""
    # Check if product exists
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    variant = ProductVariant(
        product_id=product_id,
        sku=variant_data.sku,
        size=variant_data.size,
        color=variant_data.color,
        price=variant_data.price,
        sale_price=variant_data.sale_price,
        stock=variant_data.stock,
        barcode=variant_data.barcode
    )
    
    db.add(variant)
    db.commit()
    db.refresh(variant)
    return variant

@router.put("/variants/{variant_id}", response_model=ProductVariantResponse)
def update_product_variant(
    variant_id: int,
    variant_data: ProductVariantUpdate,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """Update a product variant (admin only)"""
    variant = db.query(ProductVariant).filter(ProductVariant.id == variant_id).first()
    if not variant:
        raise HTTPException(status_code=404, detail="Product variant not found")
    
    # Update fields
    if variant_data.sku is not None:
        variant.sku = variant_data.sku
    
    if variant_data.size is not None:
        variant.size = variant_data.size
    
    if variant_data.color is not None:
        variant.color = variant_data.color
    
    if variant_data.price is not None:
        variant.price = variant_data.price
    
    if variant_data.sale_price is not None:
        variant.sale_price = variant_data.sale_price
    
    if variant_data.stock is not None:
        variant.stock = variant_data.stock
    
    if variant_data.barcode is not None:
        variant.barcode = variant_data.barcode
    
    db.commit()
    db.refresh(variant)
    return variant

@router.delete("/variants/{variant_id}")
def delete_product_variant(
    variant_id: int,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """Delete a product variant (admin only)"""
    variant = db.query(ProductVariant).filter(ProductVariant.id == variant_id).first()
    if not variant:
        raise HTTPException(status_code=404, detail="Product variant not found")
    
    db.delete(variant)
    db.commit()
    return {"message": "Product variant deleted successfully"}

@router.get("/{product_id}/variants", response_model=List[ProductVariantResponse])
def get_product_variants(product_id: int, db: Session = Depends(get_db)):
    """Get all variants of a product"""
    variants = db.query(ProductVariant).filter(ProductVariant.product_id == product_id).all()
    return variants




