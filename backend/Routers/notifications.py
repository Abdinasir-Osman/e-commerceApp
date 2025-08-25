from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
from database import get_db
from Models.models import User, Order, Notification
from Schemas.schemas import NotificationCreate, NotificationResponse
from Controllers.auth import get_current_active_user, get_current_admin_user
from sqlalchemy import and_
from Models.models import Product, ProductVariant, Review

router = APIRouter(prefix="/notifications", tags=["Notifications"])

@router.get("/", response_model=List[NotificationResponse])
async def get_user_notifications(
    page: int = Query(1, ge=1, description="Page number"),
    limit: int = Query(20, ge=1, le=100, description="Items per page"),
    unread_only: bool = Query(False, description="Show only unread notifications"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get user notifications"""
    
    query = db.query(Notification).filter(Notification.user_id == current_user.id)
    
    if unread_only:
        query = query.filter(Notification.is_read == False)
    
    # Pagination
    offset = (page - 1) * limit
    notifications = query.order_by(Notification.created_at.desc()).offset(offset).limit(limit).all()
    
    return notifications

@router.get("/unread-count")
async def get_unread_count(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get count of unread notifications"""
    
    count = db.query(Notification).filter(
        and_(
            Notification.user_id == current_user.id,
            Notification.is_read == False
        )
    ).count()
    
    return {"unread_count": count}

@router.put("/{notification_id}/read")
async def mark_notification_read(
    notification_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Mark notification as read"""
    
    notification = db.query(Notification).filter(
        and_(
            Notification.id == notification_id,
            Notification.user_id == current_user.id
        )
    ).first()
    
    if not notification:
        raise HTTPException(status_code=404, detail="Notification not found")
    
    notification.is_read = True
    notification.read_at = datetime.utcnow()
    db.commit()
    
    return {"message": "Notification marked as read"}

@router.put("/read-all")
async def mark_all_notifications_read(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Mark all notifications as read"""
    
    db.query(Notification).filter(
        and_(
            Notification.user_id == current_user.id,
            Notification.is_read == False
        )
    ).update({
        "is_read": True,
        "read_at": datetime.utcnow()
    })
    
    db.commit()
    
    return {"message": "All notifications marked as read"}

@router.delete("/{notification_id}")
async def delete_notification(
    notification_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Delete notification"""
    
    notification = db.query(Notification).filter(
        and_(
            Notification.id == notification_id,
            Notification.user_id == current_user.id
        )
    ).first()
    
    if not notification:
        raise HTTPException(status_code=404, detail="Notification not found")
    
    db.delete(notification)
    db.commit()
    
    return {"message": "Notification deleted"}

# Admin endpoints for sending notifications
@router.post("/send")
async def send_notification(
    notification_data: NotificationCreate,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin_user)
):
    """Send notification to user (admin only)"""
    
    # Check if user exists
    user = db.query(User).filter(User.id == notification_data.user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    notification = Notification(
        user_id=notification_data.user_id,
        title=notification_data.title,
        message=notification_data.message,
        type=notification_data.type,
        data=notification_data.data
    )
    
    db.add(notification)
    db.commit()
    db.refresh(notification)
    
    return notification

@router.post("/send-bulk")
async def send_bulk_notifications(
    user_ids: List[int],
    title: str,
    message: str,
    notification_type: str = "system",
    data: Optional[dict] = None,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin_user)
):
    """Send notification to multiple users (admin only)"""
    
    notifications = []
    for user_id in user_ids:
        # Check if user exists
        user = db.query(User).filter(User.id == user_id).first()
        if user:
            notification = Notification(
                user_id=user_id,
                title=title,
                message=message,
                type=notification_type,
                data=data
            )
            notifications.append(notification)
    
    db.add_all(notifications)
    db.commit()
    
    return {"message": f"Sent {len(notifications)} notifications"}

# System notification functions (to be called from other parts of the system)
def create_order_notification(order: Order, notification_type: str, db: Session):
    """Create order-related notification"""
    
    if notification_type == "order_placed":
        title = "Dalabkaaga waa la sameeyay"
        message = f"Dalabkaaga #{order.order_number} waa la sameeyay. Waxaan ku soo diri doonaa xaqiijinta."
    elif notification_type == "order_confirmed":
        title = "Dalabkaaga waa la xaqiijiyay"
        message = f"Dalabkaaga #{order.order_number} waa la xaqiijiyay. Waxaa la diyaariyay in la dirsho."
    elif notification_type == "order_shipped":
        title = "Dalabkaaga waa la dirshay"
        message = f"Dalabkaaga #{order.order_number} waa la dirshay. Waxaad ka aragtaa tracking-ka."
    elif notification_type == "order_delivered":
        title = "Dalabkaaga waa la keenay"
        message = f"Dalabkaaga #{order.order_number} waa la keenay. Fadlan noo qiimee alaabta."
    elif notification_type == "order_cancelled":
        title = "Dalabkaaga waa la kansalay"
        message = f"Dalabkaaga #{order.order_number} waa la kansalay. Fadlan la xiriir."
    else:
        return
    
    notification = Notification(
        user_id=order.user_id,
        title=title,
        message=message,
        type="order",
        data={
            "order_id": order.id,
            "order_number": order.order_number,
            "status": order.status
        }
    )
    
    db.add(notification)
    db.commit()

def create_stock_notification(product: Product, variant: ProductVariant, db: Session):
    """Create stock-related notification for admin"""
    
    if variant.stock == 0:
        title = "Stock-ka waa dhammaystiran"
        message = f"Product: {product.title} - {variant.sku} stock-kiisu waa dhammaystiran."
    elif variant.stock <= 5:
        title = "Stock hooseeya"
        message = f"Product: {product.title} - {variant.sku} stock-kiisu waa {variant.stock}."
    else:
        return
    
    # Send to all admin users
    admin_users = db.query(User).filter(User.role == "admin").all()
    
    for admin in admin_users:
        notification = Notification(
            user_id=admin.id,
            title=title,
            message=message,
            type="stock",
            data={
                "product_id": product.id,
                "variant_id": variant.id,
                "stock": variant.stock
            }
        )
        db.add(notification)
    
    db.commit()

def create_review_notification(review: Review, db: Session):
    """Create review notification for admin"""
    
    title = "Qiimeyn cusub"
    message = f"Product: {review.product.title} - Qiimeyn cusub: {review.rating}/5"
    
    # Send to all admin users
    admin_users = db.query(User).filter(User.role == "admin").all()
    
    for admin in admin_users:
        notification = Notification(
            user_id=admin.id,
            title=title,
            message=message,
            type="review",
            data={
                "review_id": review.id,
                "product_id": review.product_id,
                "rating": review.rating
            }
        )
        db.add(notification)
    
    db.commit()


