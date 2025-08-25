from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List, Optional
from database import get_db
from Models.models import Review, Product, Order, User, ProductVariant, OrderItem
from Schemas.schemas import ReviewCreate, ReviewUpdate, ReviewResponse
from Controllers.auth import get_current_active_user, get_current_admin_user

router = APIRouter(prefix="/reviews", tags=["Reviews"])

@router.get("/product/{product_id}", response_model=List[ReviewResponse])
def get_product_reviews(
    product_id: int,
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=50),
    db: Session = Depends(get_db)
):
    """Get reviews for a specific product"""
    # Check if product exists
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    offset = (page - 1) * limit
    reviews = db.query(Review).filter(
        Review.product_id == product_id,
        Review.is_approved == True
    ).order_by(Review.created_at.desc()).offset(offset).limit(limit).all()
    
    return reviews

@router.post("/", response_model=ReviewResponse)
def create_review(
    review_data: ReviewCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Create a new review"""
    # Check if product exists
    product = db.query(Product).filter(Product.id == review_data.product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    # Check if user has purchased this product
    order = db.query(Order).filter(
        Order.user_id == current_user.id,
        Order.status == "delivered"
    ).join(OrderItem).filter(
        OrderItem.variant_id.in_(
            db.query(ProductVariant.id).filter(ProductVariant.product_id == review_data.product_id)
        )
    ).first()
    
    if not order:
        raise HTTPException(status_code=400, detail="You can only review products you have purchased")
    
    # Check if user already reviewed this product
    existing_review = db.query(Review).filter(
        Review.user_id == current_user.id,
        Review.product_id == review_data.product_id
    ).first()
    
    if existing_review:
        raise HTTPException(status_code=400, detail="You have already reviewed this product")
    
    # Create review
    review = Review(
        user_id=current_user.id,
        product_id=review_data.product_id,
        order_id=order.id,
        rating=review_data.rating,
        comment=review_data.comment,
        is_approved=False  # Requires admin approval
    )
    
    db.add(review)
    db.commit()
    db.refresh(review)
    
    # Update product rating
    update_product_rating(review_data.product_id, db)
    
    return review

@router.put("/{review_id}", response_model=ReviewResponse)
def update_review(
    review_id: int,
    review_update: ReviewUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Update a review"""
    review = db.query(Review).filter(
        Review.id == review_id,
        Review.user_id == current_user.id
    ).first()
    
    if not review:
        raise HTTPException(status_code=404, detail="Review not found")
    
    # Update fields
    if review_update.rating is not None:
        review.rating = review_update.rating
    
    if review_update.comment is not None:
        review.comment = review_update.comment
    
    # Reset approval status since review was modified
    review.is_approved = False
    
    db.commit()
    db.refresh(review)
    
    # Update product rating
    update_product_rating(review.product_id, db)
    
    return review

@router.delete("/{review_id}")
def delete_review(
    review_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Delete a review"""
    review = db.query(Review).filter(
        Review.id == review_id,
        Review.user_id == current_user.id
    ).first()
    
    if not review:
        raise HTTPException(status_code=404, detail="Review not found")
    
    product_id = review.product_id
    db.delete(review)
    db.commit()
    
    # Update product rating
    update_product_rating(product_id, db)
    
    return {"message": "Review deleted successfully"}

@router.get("/my-reviews", response_model=List[ReviewResponse])
def get_my_reviews(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get current user's reviews"""
    reviews = db.query(Review).filter(Review.user_id == current_user.id).order_by(Review.created_at.desc()).all()
    return reviews

# Admin endpoints
@router.get("/admin/pending", response_model=List[ReviewResponse])
def get_pending_reviews(
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """Get pending reviews for approval (admin only)"""
    offset = (page - 1) * limit
    reviews = db.query(Review).filter(
        Review.is_approved == False
    ).order_by(Review.created_at.desc()).offset(offset).limit(limit).all()
    
    return reviews

@router.post("/admin/{review_id}/approve")
def approve_review(
    review_id: int,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """Approve a review (admin only)"""
    review = db.query(Review).filter(Review.id == review_id).first()
    if not review:
        raise HTTPException(status_code=404, detail="Review not found")
    
    review.is_approved = True
    db.commit()
    
    # Update product rating
    update_product_rating(review.product_id, db)
    
    return {"message": "Review approved successfully"}

@router.post("/admin/{review_id}/reject")
def reject_review(
    review_id: int,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """Reject a review (admin only)"""
    review = db.query(Review).filter(Review.id == review_id).first()
    if not review:
        raise HTTPException(status_code=404, detail="Review not found")
    
    db.delete(review)
    db.commit()
    
    # Update product rating
    update_product_rating(review.product_id, db)
    
    return {"message": "Review rejected and deleted"}

@router.get("/admin/stats")
def get_review_stats(
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """Get review statistics (admin only)"""
    total_reviews = db.query(Review).count()
    approved_reviews = db.query(Review).filter(Review.is_approved == True).count()
    pending_reviews = db.query(Review).filter(Review.is_approved == False).count()
    
    # Average rating
    avg_rating = db.query(Review).filter(Review.is_approved == True).with_entities(
        func.avg(Review.rating)
    ).scalar() or 0.0
    
    return {
        "total_reviews": total_reviews,
        "approved_reviews": approved_reviews,
        "pending_reviews": pending_reviews,
        "average_rating": round(float(avg_rating), 2)
    }

def update_product_rating(product_id: int, db: Session):
    """Update product's average rating and count"""
    # Calculate new average rating
    result = db.query(
        func.avg(Review.rating).label('avg_rating'),
        func.count(Review.id).label('count')
    ).filter(
        Review.product_id == product_id,
        Review.is_approved == True
    ).first()
    
    product = db.query(Product).filter(Product.id == product_id).first()
    if product:
        product.rating_avg = float(result.avg_rating) if result.avg_rating else 0.0
        product.rating_count = result.count
        db.commit()




