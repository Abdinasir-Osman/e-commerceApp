from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List, Optional
from datetime import datetime, timedelta
from database import get_db
from Models.models import Order, OrderItem, CartItem, ProductVariant, User, OrderStatus, PaymentStatus
from Schemas.schemas import OrderCreate, OrderUpdate, OrderResponse, OrderItemResponse
from Controllers.auth import get_current_active_user, get_current_admin_user
from Utilities.utils import generate_order_number, calculate_shipping_fee

router = APIRouter(prefix="/orders", tags=["Orders"])

@router.get("/", response_model=List[OrderResponse])
def get_orders(
    status: Optional[str] = Query(None),
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get user's orders"""
    query = db.query(Order).filter(Order.user_id == current_user.id)
    
    if status:
        query = query.filter(Order.status == status)
    
    offset = (page - 1) * limit
    orders = query.order_by(Order.created_at.desc()).offset(offset).limit(limit).all()
    
    return orders

@router.get("/{order_id}", response_model=OrderResponse)
def get_order(
    order_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get a specific order"""
    order = db.query(Order).filter(
        Order.id == order_id,
        Order.user_id == current_user.id
    ).first()
    
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    
    return order

@router.post("/", response_model=OrderResponse)
def create_order(
    order_data: OrderCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Create a new order from cart"""
    # Get cart items
    cart_items = db.query(CartItem).filter(CartItem.user_id == current_user.id).all()
    if not cart_items:
        raise HTTPException(status_code=400, detail="Cart is empty")
    
    # Calculate totals
    subtotal = 0.0
    order_items = []
    
    for cart_item in cart_items:
        variant = db.query(ProductVariant).filter(ProductVariant.id == cart_item.variant_id).first()
        if not variant:
            raise HTTPException(status_code=400, detail=f"Product variant {cart_item.variant_id} not found")
        
        if variant.stock < cart_item.quantity:
            raise HTTPException(status_code=400, detail=f"Insufficient stock for {variant.sku}")
        
        price = variant.sale_price if variant.sale_price else variant.price
        item_total = price * cart_item.quantity
        subtotal += item_total
        
        # Create order item snapshot
        order_item = OrderItem(
            variant_id=cart_item.variant_id,
            product_snapshot={
                "id": variant.product.id,
                "title": variant.product.title,
                "slug": variant.product.slug,
                "images": variant.product.images
            },
            variant_snapshot={
                "id": variant.id,
                "sku": variant.sku,
                "size": variant.size,
                "color": variant.color,
                "price": variant.price,
                "sale_price": variant.sale_price
            },
            quantity=cart_item.quantity,
            price=price,
            total=item_total
        )
        order_items.append(order_item)
    
    # Calculate shipping fee
    shipping_fee = calculate_shipping_fee(order_data.shipping_address)
    
    # Create order
    order = Order(
        user_id=current_user.id,
        order_number=generate_order_number(),
        status=OrderStatus.PENDING,
        subtotal=subtotal,
        discount=order_data.discount or 0.0,
        shipping_fee=shipping_fee,
        total=subtotal + shipping_fee - (order_data.discount or 0.0),
        payment_method=order_data.payment_method,
        payment_status=PaymentStatus.PENDING,
        shipping_address=order_data.shipping_address,
        delivery_notes=order_data.delivery_notes
    )
    
    db.add(order)
    db.flush()  # Get order ID
    
    # Add order items
    for item in order_items:
        item.order_id = order.id
        db.add(item)
    
    # Update stock
    for cart_item in cart_items:
        variant = db.query(ProductVariant).filter(ProductVariant.id == cart_item.variant_id).first()
        variant.stock -= cart_item.quantity
    
    # Clear cart
    db.query(CartItem).filter(CartItem.user_id == current_user.id).delete()
    
    db.commit()
    db.refresh(order)
    return order

@router.put("/{order_id}", response_model=OrderResponse)
def update_order(
    order_id: int,
    order_update: OrderUpdate,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """Update order status (admin only)"""
    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    
    # Update status
    if order_update.status:
        order.status = order_update.status
        
        # Update timestamps based on status
        if order_update.status == OrderStatus.CONFIRMED:
            order.confirmed_at = datetime.utcnow()
        elif order_update.status == OrderStatus.SHIPPED:
            order.shipped_at = datetime.utcnow()
        elif order_update.status == OrderStatus.DELIVERED:
            order.delivered_at = datetime.utcnow()
        elif order_update.status == OrderStatus.CANCELLED:
            order.cancelled_at = datetime.utcnow()
    
    # Update payment status
    if order_update.payment_status:
        order.payment_status = order_update.payment_status
    
    # Update courier info
    if order_update.courier_info:
        order.courier_info = order_update.courier_info
    
    db.commit()
    db.refresh(order)
    return order

@router.get("/{order_id}/tracking")
def get_order_tracking(
    order_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get order tracking information"""
    order = db.query(Order).filter(
        Order.id == order_id,
        Order.user_id == current_user.id
    ).first()
    
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    
    return {
        "order_number": order.order_number,
        "status": order.status,
        "created_at": order.created_at,
        "confirmed_at": order.confirmed_at,
        "shipped_at": order.shipped_at,
        "delivered_at": order.delivered_at,
        "cancelled_at": order.cancelled_at,
        "courier_info": order.courier_info
    }

@router.post("/{order_id}/cancel")
def cancel_order(
    order_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Cancel an order"""
    order = db.query(Order).filter(
        Order.id == order_id,
        Order.user_id == current_user.id
    ).first()
    
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    
    if order.status not in [OrderStatus.PENDING, OrderStatus.CONFIRMED]:
        raise HTTPException(status_code=400, detail="Order cannot be cancelled")
    
    order.status = OrderStatus.CANCELLED
    order.cancelled_at = datetime.utcnow()
    
    # Restore stock
    order_items = db.query(OrderItem).filter(OrderItem.order_id == order_id).all()
    for item in order_items:
        variant = db.query(ProductVariant).filter(ProductVariant.id == item.variant_id).first()
        if variant:
            variant.stock += item.quantity
    
    db.commit()
    return {"message": "Order cancelled successfully"}

# Admin endpoints
@router.get("/admin/all", response_model=List[OrderResponse])
def get_all_orders(
    status: Optional[str] = Query(None),
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """Get all orders (admin only)"""
    query = db.query(Order)
    
    if status:
        query = query.filter(Order.status == status)
    
    offset = (page - 1) * limit
    orders = query.order_by(Order.created_at.desc()).offset(offset).limit(limit).all()
    
    return orders

@router.get("/admin/stats")
def get_order_stats(
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """Get order statistics (admin only)"""
    total_orders = db.query(Order).count()
    pending_orders = db.query(Order).filter(Order.status == OrderStatus.PENDING).count()
    confirmed_orders = db.query(Order).filter(Order.status == OrderStatus.CONFIRMED).count()
    shipped_orders = db.query(Order).filter(Order.status == OrderStatus.SHIPPED).count()
    delivered_orders = db.query(Order).filter(Order.status == OrderStatus.DELIVERED).count()
    cancelled_orders = db.query(Order).filter(Order.status == OrderStatus.CANCELLED).count()
    
    # Today's orders
    today = datetime.utcnow().date()
    today_orders = db.query(Order).filter(
        Order.created_at >= today
    ).count()
    
    # Total revenue
    total_revenue = db.query(Order).filter(
        Order.status == OrderStatus.DELIVERED
    ).with_entities(func.sum(Order.total)).scalar() or 0.0
    
    return {
        "total_orders": total_orders,
        "pending_orders": pending_orders,
        "confirmed_orders": confirmed_orders,
        "shipped_orders": shipped_orders,
        "delivered_orders": delivered_orders,
        "cancelled_orders": cancelled_orders,
        "today_orders": today_orders,
        "total_revenue": total_revenue
    }




