from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime
from database import get_db
from Models.models import CartItem, ProductVariant, Product, User
from Schemas.schemas import CartItemCreate, CartItemUpdate, CartItemResponse
from Controllers.auth import get_current_active_user

router = APIRouter(prefix="/cart", tags=["Cart"])

@router.get("/", response_model=List[CartItemResponse])
def get_cart_items(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get user's cart items"""
    cart_items = db.query(CartItem).filter(CartItem.user_id == current_user.id).all()
    return cart_items

@router.post("/add", response_model=CartItemResponse)
def add_to_cart(
    cart_item: CartItemCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Add item to cart"""
    # Check if variant exists and has stock
    variant = db.query(ProductVariant).filter(ProductVariant.id == cart_item.variant_id).first()
    if not variant:
        raise HTTPException(status_code=404, detail="Product variant not found")
    
    if variant.stock < cart_item.quantity:
        raise HTTPException(status_code=400, detail="Insufficient stock")
    
    # Check if item already exists in cart
    existing_item = db.query(CartItem).filter(
        CartItem.user_id == current_user.id,
        CartItem.variant_id == cart_item.variant_id
    ).first()
    
    if existing_item:
        # Update quantity
        new_quantity = existing_item.quantity + cart_item.quantity
        if new_quantity > variant.stock:
            raise HTTPException(status_code=400, detail="Insufficient stock")
        
        existing_item.quantity = new_quantity
        existing_item.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(existing_item)
        return existing_item
    else:
        # Create new cart item
        new_item = CartItem(
            user_id=current_user.id,
            variant_id=cart_item.variant_id,
            quantity=cart_item.quantity
        )
        db.add(new_item)
        db.commit()
        db.refresh(new_item)
        return new_item

@router.put("/{item_id}", response_model=CartItemResponse)
def update_cart_item(
    item_id: int,
    cart_item_update: CartItemUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Update cart item quantity"""
    cart_item = db.query(CartItem).filter(
        CartItem.id == item_id,
        CartItem.user_id == current_user.id
    ).first()
    
    if not cart_item:
        raise HTTPException(status_code=404, detail="Cart item not found")
    
    # Check stock availability
    variant = db.query(ProductVariant).filter(ProductVariant.id == cart_item.variant_id).first()
    if variant.stock < cart_item_update.quantity:
        raise HTTPException(status_code=400, detail="Insufficient stock")
    
    cart_item.quantity = cart_item_update.quantity
    cart_item.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(cart_item)
    return cart_item

@router.delete("/{item_id}")
def remove_from_cart(
    item_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Remove item from cart"""
    cart_item = db.query(CartItem).filter(
        CartItem.id == item_id,
        CartItem.user_id == current_user.id
    ).first()
    
    if not cart_item:
        raise HTTPException(status_code=404, detail="Cart item not found")
    
    db.delete(cart_item)
    db.commit()
    return {"message": "Item removed from cart"}

@router.delete("/")
def clear_cart(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Clear all items from cart"""
    db.query(CartItem).filter(CartItem.user_id == current_user.id).delete()
    db.commit()
    return {"message": "Cart cleared"}

@router.get("/summary")
def get_cart_summary(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get cart summary with totals"""
    cart_items = db.query(CartItem).filter(CartItem.user_id == current_user.id).all()
    
    total_items = 0
    subtotal = 0.0
    
    for item in cart_items:
        variant = db.query(ProductVariant).filter(ProductVariant.id == item.variant_id).first()
        if variant:
            price = variant.sale_price if variant.sale_price else variant.price
            total_items += item.quantity
            subtotal += price * item.quantity
    
    return {
        "total_items": total_items,
        "subtotal": subtotal,
        "shipping_fee": 0.0,  # Calculate based on delivery method
        "total": subtotal
    }

@router.post("/validate")
def validate_cart(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Validate cart items (check stock, prices, etc.)"""
    cart_items = db.query(CartItem).filter(CartItem.user_id == current_user.id).all()
    
    validation_errors = []
    
    for item in cart_items:
        variant = db.query(ProductVariant).filter(ProductVariant.id == item.variant_id).first()
        if not variant:
            validation_errors.append(f"Product variant {item.variant_id} not found")
        elif variant.stock < item.quantity:
            validation_errors.append(f"Insufficient stock for variant {variant.sku}")
    
    if validation_errors:
        raise HTTPException(status_code=400, detail={"errors": validation_errors})
    
    return {"message": "Cart is valid"}




