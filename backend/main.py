from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import os

from database import engine
from Models.models import Base
from Routers import auth, categories, products, cart, orders, reviews, addresses, search, analytics, notifications
from config import settings

# Create database tables
Base.metadata.create_all(bind=engine)

# Create FastAPI app
app = FastAPI(
    title="KaboMart API",
    description="E-commerce API for KaboMart - Somali Shoe Store",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify your frontend domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files for uploads
if os.path.exists(settings.upload_dir):
    app.mount("/uploads", StaticFiles(directory=settings.upload_dir), name="uploads")

# Include routers
app.include_router(auth.router, prefix="/api/v1")
app.include_router(categories.router, prefix="/api/v1")
app.include_router(products.router, prefix="/api/v1")
app.include_router(cart.router, prefix="/api/v1")
app.include_router(orders.router, prefix="/api/v1")
app.include_router(reviews.router, prefix="/api/v1")
app.include_router(addresses.router, prefix="/api/v1")
app.include_router(search.router, prefix="/api/v1")
app.include_router(analytics.router, prefix="/api/v1")
app.include_router(notifications.router, prefix="/api/v1")

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Welcome to KaboMart API",
        "version": "1.0.0",
        "documentation": {
            "swagger_ui": "/docs",
            "redoc": "/redoc"
        },
        "api_endpoints": {
            "auth": "/api/v1/auth",
            "categories": "/api/v1/categories", 
            "products": "/api/v1/products",
            "cart": "/api/v1/cart",
            "orders": "/api/v1/orders",
            "reviews": "/api/v1/reviews",
            "addresses": "/api/v1/addresses",
            "search": "/api/v1/search",
            "analytics": "/api/v1/analytics",
            "notifications": "/api/v1/notifications"
        },
        "quick_links": {
            "health_check": "/health",
            "api_info": "/api/v1"
        }
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "message": "KaboMart API is running"}

@app.get("/api/v1")
async def api_info():
    """API information"""
    return {
        "name": "KaboMart API",
        "version": "1.0.0",
        "description": "E-commerce API for KaboMart - Somali Shoe Store",
        "endpoints": {
            "auth": "/api/v1/auth",
            "categories": "/api/v1/categories",
            "products": "/api/v1/products",
            "cart": "/api/v1/cart",
            "orders": "/api/v1/orders",
            "reviews": "/api/v1/reviews",
            "addresses": "/api/v1/addresses"
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug
    )
