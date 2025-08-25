from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, desc, and_, extract
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
from database import get_db
from Models.models import Order, OrderItem, Product, ProductVariant, Category, User, Review
from Controllers.auth import get_current_admin_user

router = APIRouter(prefix="/analytics", tags=["Analytics"])

@router.get("/dashboard")
async def get_dashboard_stats(
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin_user)
):
    """Get dashboard statistics"""
    
    # Total orders
    total_orders = db.query(func.count(Order.id)).scalar()
    
    # Total revenue
    total_revenue = db.query(func.sum(Order.total)).filter(
        Order.payment_status == "paid"
    ).scalar() or 0
    
    # Total customers
    total_customers = db.query(func.count(User.id)).filter(
        User.role == "customer"
    ).scalar()
    
    # Total products
    total_products = db.query(func.count(Product.id)).scalar()
    
    # Recent orders (last 7 days)
    week_ago = datetime.utcnow() - timedelta(days=7)
    recent_orders = db.query(func.count(Order.id)).filter(
        Order.created_at >= week_ago
    ).scalar()
    
    # Recent revenue (last 7 days)
    recent_revenue = db.query(func.sum(Order.total)).filter(
        and_(
            Order.payment_status == "paid",
            Order.created_at >= week_ago
        )
    ).scalar() or 0
    
    # Low stock products
    low_stock_products = db.query(func.count(ProductVariant.id)).filter(
        ProductVariant.stock <= 5
    ).scalar()
    
    # Pending orders
    pending_orders = db.query(func.count(Order.id)).filter(
        Order.status == "pending"
    ).scalar()
    
    return {
        "total_orders": total_orders,
        "total_revenue": float(total_revenue),
        "total_customers": total_customers,
        "total_products": total_products,
        "recent_orders": recent_orders,
        "recent_revenue": float(recent_revenue),
        "low_stock_products": low_stock_products,
        "pending_orders": pending_orders
    }

@router.get("/sales")
async def get_sales_analytics(
    period: str = Query("week", description="Period: day, week, month, year"),
    start_date: Optional[str] = Query(None, description="Start date (YYYY-MM-DD)"),
    end_date: Optional[str] = Query(None, description="End date (YYYY-MM-DD)"),
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin_user)
):
    """Get sales analytics"""
    
    query = db.query(Order).filter(Order.payment_status == "paid")
    
    if start_date and end_date:
        start = datetime.strptime(start_date, "%Y-%m-%d")
        end = datetime.strptime(end_date, "%Y-%m-%d") + timedelta(days=1)
        query = query.filter(
            and_(Order.created_at >= start, Order.created_at < end)
        )
    else:
        if period == "day":
            start = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
        elif period == "week":
            start = datetime.utcnow() - timedelta(days=7)
        elif period == "month":
            start = datetime.utcnow() - timedelta(days=30)
        elif period == "year":
            start = datetime.utcnow() - timedelta(days=365)
        else:
            start = datetime.utcnow() - timedelta(days=7)
        
        query = query.filter(Order.created_at >= start)
    
    # Group by date
    if period == "day":
        sales_data = db.query(
            func.date(Order.created_at).label('date'),
            func.count(Order.id).label('orders'),
            func.sum(Order.total).label('revenue')
        ).filter(
            and_(
                Order.payment_status == "paid",
                Order.created_at >= start
            )
        ).group_by(func.date(Order.created_at)).all()
    else:
        sales_data = db.query(
            func.date(Order.created_at).label('date'),
            func.count(Order.id).label('orders'),
            func.sum(Order.total).label('revenue')
        ).filter(
            and_(
                Order.payment_status == "paid",
                Order.created_at >= start
            )
        ).group_by(func.date(Order.created_at)).all()
    
    return {
        "period": period,
        "data": [
            {
                "date": str(item.date),
                "orders": item.orders,
                "revenue": float(item.revenue) if item.revenue else 0
            }
            for item in sales_data
        ]
    }

@router.get("/top-products")
async def get_top_products(
    limit: int = Query(10, ge=1, le=50, description="Number of products"),
    period: str = Query("all", description="Period: all, week, month"),
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin_user)
):
    """Get top selling products"""
    
    query = db.query(
        Product.id,
        Product.title,
        Product.brand,
        func.sum(OrderItem.quantity).label('total_sold'),
        func.sum(OrderItem.quantity * OrderItem.price).label('total_revenue')
    ).join(OrderItem).join(Order).filter(
        Order.payment_status == "paid"
    )
    
    if period == "week":
        week_ago = datetime.utcnow() - timedelta(days=7)
        query = query.filter(Order.created_at >= week_ago)
    elif period == "month":
        month_ago = datetime.utcnow() - timedelta(days=30)
        query = query.filter(Order.created_at >= month_ago)
    
    top_products = query.group_by(Product.id).order_by(
        desc(func.sum(OrderItem.quantity))
    ).limit(limit).all()
    
    return [
        {
            "id": item.id,
            "title": item.title,
            "brand": item.brand,
            "total_sold": item.total_sold,
            "total_revenue": float(item.total_revenue) if item.total_revenue else 0
        }
        for item in top_products
    ]

@router.get("/top-categories")
async def get_top_categories(
    limit: int = Query(10, ge=1, le=50, description="Number of categories"),
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin_user)
):
    """Get top performing categories"""
    
    top_categories = db.query(
        Category.id,
        Category.name,
        func.count(Product.id).label('product_count'),
        func.sum(OrderItem.quantity).label('total_sold'),
        func.sum(OrderItem.quantity * OrderItem.price).label('total_revenue')
    ).join(Product).join(OrderItem).join(Order).filter(
        Order.payment_status == "paid"
    ).group_by(Category.id).order_by(
        desc(func.sum(OrderItem.quantity * OrderItem.price))
    ).limit(limit).all()
    
    return [
        {
            "id": item.id,
            "name": item.name,
            "product_count": item.product_count,
            "total_sold": item.total_sold,
            "total_revenue": float(item.total_revenue) if item.total_revenue else 0
        }
        for item in top_categories
    ]

@router.get("/customer-analytics")
async def get_customer_analytics(
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin_user)
):
    """Get customer analytics"""
    
    # Total customers
    total_customers = db.query(func.count(User.id)).filter(
        User.role == "customer"
    ).scalar()
    
    # New customers (last 30 days)
    month_ago = datetime.utcnow() - timedelta(days=30)
    new_customers = db.query(func.count(User.id)).filter(
        and_(
            User.role == "customer",
            User.created_at >= month_ago
        )
    ).scalar()
    
    # Top customers by order value
    top_customers = db.query(
        User.id,
        User.name,
        User.email,
        func.count(Order.id).label('order_count'),
        func.sum(Order.total).label('total_spent')
    ).join(Order).filter(
        Order.payment_status == "paid"
    ).group_by(User.id).order_by(
        desc(func.sum(Order.total))
    ).limit(10).all()
    
    return {
        "total_customers": total_customers,
        "new_customers": new_customers,
        "top_customers": [
            {
                "id": item.id,
                "name": item.name,
                "email": item.email,
                "order_count": item.order_count,
                "total_spent": float(item.total_spent) if item.total_spent else 0
            }
            for item in top_customers
        ]
    }

@router.get("/inventory")
async def get_inventory_analytics(
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin_user)
):
    """Get inventory analytics"""
    
    # Total variants
    total_variants = db.query(func.count(ProductVariant.id)).scalar()
    
    # Out of stock variants
    out_of_stock = db.query(func.count(ProductVariant.id)).filter(
        ProductVariant.stock == 0
    ).scalar()
    
    # Low stock variants (5 or less)
    low_stock = db.query(func.count(ProductVariant.id)).filter(
        and_(
            ProductVariant.stock > 0,
            ProductVariant.stock <= 5
        )
    ).scalar()
    
    # Products with variants
    products_with_variants = db.query(func.count(Product.id)).join(ProductVariant).scalar()
    
    # Low stock products
    low_stock_products = db.query(Product).join(ProductVariant).filter(
        and_(
            ProductVariant.stock > 0,
            ProductVariant.stock <= 5
        )
    ).distinct().all()
    
    return {
        "total_variants": total_variants,
        "out_of_stock": out_of_stock,
        "low_stock": low_stock,
        "products_with_variants": products_with_variants,
        "low_stock_products": [
            {
                "id": p.id,
                "title": p.title,
                "brand": p.brand,
                "variants": [
                    {
                        "id": v.id,
                        "sku": v.sku,
                        "size": v.size,
                        "color": v.color,
                        "stock": v.stock
                    }
                    for v in p.variants if v.stock <= 5
                ]
            }
            for p in low_stock_products
        ]
    }

@router.get("/reviews-analytics")
async def get_reviews_analytics(
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin_user)
):
    """Get reviews analytics"""
    
    # Total reviews
    total_reviews = db.query(func.count(Review.id)).scalar()
    
    # Average rating
    avg_rating = db.query(func.avg(Review.rating)).scalar() or 0
    
    # Rating distribution
    rating_distribution = db.query(
        Review.rating,
        func.count(Review.id).label('count')
    ).group_by(Review.rating).order_by(Review.rating).all()
    
    # Recent reviews (last 7 days)
    week_ago = datetime.utcnow() - timedelta(days=7)
    recent_reviews = db.query(func.count(Review.id)).filter(
        Review.created_at >= week_ago
    ).scalar()
    
    # Top rated products
    top_rated_products = db.query(
        Product.id,
        Product.title,
        Product.brand,
        func.avg(Review.rating).label('avg_rating'),
        func.count(Review.id).label('review_count')
    ).join(Review).group_by(Product.id).having(
        func.count(Review.id) >= 1
    ).order_by(
        desc(func.avg(Review.rating))
    ).limit(10).all()
    
    return {
        "total_reviews": total_reviews,
        "average_rating": float(avg_rating),
        "recent_reviews": recent_reviews,
        "rating_distribution": [
            {
                "rating": item.rating,
                "count": item.count
            }
            for item in rating_distribution
        ],
        "top_rated_products": [
            {
                "id": item.id,
                "title": item.title,
                "brand": item.brand,
                "avg_rating": float(item.avg_rating),
                "review_count": item.review_count
            }
            for item in top_rated_products
        ]
    }


