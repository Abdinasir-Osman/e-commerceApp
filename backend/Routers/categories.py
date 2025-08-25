from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
from database import get_db
from Models.models import Category, Product
from Schemas.schemas import CategoryCreate, CategoryUpdate, CategoryResponse
from Controllers.auth import get_current_admin_user, get_current_active_user
from Utilities.utils import generate_unique_slug
from Models.models import User

router = APIRouter(prefix="/categories", tags=["Categories"])

@router.get("/", response_model=List[CategoryResponse])
def get_categories(
    parent_id: Optional[int] = Query(None),
    is_active: Optional[bool] = Query(True),
    db: Session = Depends(get_db)
):
    """Get all categories with optional filtering"""
    query = db.query(Category)
    
    if parent_id is not None:
        query = query.filter(Category.parent_id == parent_id)
    else:
        query = query.filter(Category.parent_id.is_(None))
    
    if is_active is not None:
        query = query.filter(Category.is_active == is_active)
    
    categories = query.all()
    return categories

@router.get("/tree", response_model=List[CategoryResponse])
def get_category_tree(db: Session = Depends(get_db)):
    """Get categories in tree structure"""
    def build_tree(parent_id=None):
        categories = db.query(Category).filter(Category.parent_id == parent_id).all()
        for category in categories:
            category.children = build_tree(category.id)
        return categories
    
    return build_tree()

@router.get("/{category_id}", response_model=CategoryResponse)
def get_category(category_id: int, db: Session = Depends(get_db)):
    """Get a specific category by ID"""
    category = db.query(Category).filter(Category.id == category_id).first()
    if not category:
        raise HTTPException(status_code=404, detail="Category not found")
    return category

@router.post("/", response_model=CategoryResponse)
def create_category(
    category_data: CategoryCreate,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """Create a new category (admin only)"""
    # Generate unique slug
    slug = generate_unique_slug(db, Category, category_data.name)
    
    category = Category(
        name=category_data.name,
        slug=slug,
        description=category_data.description,
        parent_id=category_data.parent_id,
        is_active=category_data.is_active,
        image_url=category_data.image_url
    )
    
    db.add(category)
    db.commit()
    db.refresh(category)
    return category

@router.put("/{category_id}", response_model=CategoryResponse)
def update_category(
    category_id: int,
    category_data: CategoryUpdate,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """Update a category (admin only)"""
    category = db.query(Category).filter(Category.id == category_id).first()
    if not category:
        raise HTTPException(status_code=404, detail="Category not found")
    
    # Update fields
    if category_data.name is not None:
        category.name = category_data.name
        category.slug = generate_unique_slug(db, Category, category_data.name, exclude_id=category_id)
    
    if category_data.description is not None:
        category.description = category_data.description
    
    if category_data.parent_id is not None:
        category.parent_id = category_data.parent_id
    
    if category_data.is_active is not None:
        category.is_active = category_data.is_active
    
    if category_data.image_url is not None:
        category.image_url = category_data.image_url
    
    category.updated_at = datetime.utcnow()
    
    db.commit()
    db.refresh(category)
    return category

@router.delete("/{category_id}")
def delete_category(
    category_id: int,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """Delete a category (admin only)"""
    category = db.query(Category).filter(Category.id == category_id).first()
    if not category:
        raise HTTPException(status_code=404, detail="Category not found")
    
    # Check if category has children
    children = db.query(Category).filter(Category.parent_id == category_id).count()
    if children > 0:
        raise HTTPException(
            status_code=400,
            detail="Cannot delete category with subcategories. Delete subcategories first."
        )
    
    # Check if category has products
    products = db.query(Product).filter(Product.category_id == category_id).count()
    if products > 0:
        raise HTTPException(
            status_code=400,
            detail="Cannot delete category with products. Move or delete products first."
        )
    
    db.delete(category)
    db.commit()
    return {"message": "Category deleted successfully"}

@router.get("/{category_id}/children", response_model=List[CategoryResponse])
def get_category_children(category_id: int, db: Session = Depends(get_db)):
    """Get children of a specific category"""
    children = db.query(Category).filter(Category.parent_id == category_id).all()
    return children




