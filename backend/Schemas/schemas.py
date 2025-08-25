from pydantic import BaseModel, EmailStr, validator
from typing import Optional, List, Dict, Any
from datetime import datetime
from Models.models import UserRole, OrderStatus, PaymentStatus, PaymentMethod

# Base schemas
class BaseSchema(BaseModel):
    class Config:
        from_attributes = True

# User schemas
class UserBase(BaseSchema):
    name: str
    email: EmailStr
    phone: Optional[str] = None

class UserCreate(UserBase):
    password: str

class UserLogin(BaseSchema):
    email: EmailStr
    password: str

class UserUpdate(BaseSchema):
    name: Optional[str] = None
    phone: Optional[str] = None

class UserResponse(UserBase):
    id: int
    role: UserRole
    is_active: bool
    created_at: datetime

class UserWithToken(UserResponse):
    access_token: str
    token_type: str = "bearer"

# Address schemas
class AddressBase(BaseSchema):
    full_name: str
    phone: str
    region: str
    district: str
    street: str
    notes: Optional[str] = None
    is_default: bool = False

class AddressCreate(AddressBase):
    pass

class AddressUpdate(BaseSchema):
    full_name: Optional[str] = None
    phone: Optional[str] = None
    region: Optional[str] = None
    district: Optional[str] = None
    street: Optional[str] = None
    notes: Optional[str] = None
    is_default: Optional[bool] = None

class AddressResponse(AddressBase):
    id: int
    user_id: int
    created_at: datetime

    class Config:
        from_attributes = True


# Notification schemas
class NotificationBase(BaseSchema):
    title: str
    message: str
    type: str = "system"
    data: Optional[Dict[str, Any]] = None

class NotificationCreate(NotificationBase):
    user_id: int

class NotificationResponse(NotificationBase):
    id: int
    user_id: int
    is_read: bool
    read_at: Optional[datetime] = None
    created_at: datetime

    class Config:
        from_attributes = True


# Category schemas
class CategoryBase(BaseSchema):
    name: str
    description: Optional[str] = None
    parent_id: Optional[int] = None
    is_active: bool = True
    image_url: Optional[str] = None

class CategoryCreate(CategoryBase):
    pass

class CategoryUpdate(BaseSchema):
    name: Optional[str] = None
    description: Optional[str] = None
    parent_id: Optional[int] = None
    is_active: Optional[bool] = None
    image_url: Optional[str] = None

class CategoryResponse(CategoryBase):
    id: int
    slug: str
    created_at: datetime
    updated_at: Optional[datetime] = None
    children: List['CategoryResponse'] = []
    products_count: Optional[int] = 0

# Product schemas
class ProductBase(BaseSchema):
    title: str
    description: Optional[str] = None
    category_id: int
    brand: Optional[str] = None
    tags: Optional[List[str]] = []
    is_active: bool = True

class ProductCreate(ProductBase):
    images: Optional[List[str]] = []

class ProductUpdate(BaseSchema):
    title: Optional[str] = None
    description: Optional[str] = None
    category_id: Optional[int] = None
    brand: Optional[str] = None
    tags: Optional[List[str]] = None
    images: Optional[List[str]] = None
    is_active: Optional[bool] = None

class ProductResponse(ProductBase):
    id: int
    slug: str
    images: List[str]
    rating_avg: float
    rating_count: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    category: CategoryResponse
    variants: List['ProductVariantResponse'] = []

# Product Variant schemas
class ProductVariantBase(BaseSchema):
    size: str
    color: str
    price: float
    sale_price: Optional[float] = None
    stock: int = 0
    barcode: Optional[str] = None

class ProductVariantCreate(ProductVariantBase):
    product_id: int
    sku: str

class ProductVariantUpdate(BaseSchema):
    size: Optional[str] = None
    color: Optional[str] = None
    price: Optional[float] = None
    sale_price: Optional[float] = None
    stock: Optional[int] = None
    barcode: Optional[str] = None

class ProductVariantResponse(ProductVariantBase):
    id: int
    product_id: int
    sku: str
    created_at: datetime
    updated_at: Optional[datetime] = None

# Cart schemas
class CartItemBase(BaseSchema):
    variant_id: int
    quantity: int = 1

class CartItemCreate(CartItemBase):
    pass

class CartItemUpdate(BaseSchema):
    quantity: int

class CartItemResponse(CartItemBase):
    id: int
    user_id: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    variant: ProductVariantResponse
    product: ProductResponse

# Order schemas
class OrderBase(BaseSchema):
    payment_method: PaymentMethod = PaymentMethod.COD
    delivery_notes: Optional[str] = None

class OrderCreate(OrderBase):
    shipping_address: Dict[str, Any]
    items: List[Dict[str, Any]]  # Simplified for creation

class OrderUpdate(BaseSchema):
    status: Optional[OrderStatus] = None
    payment_status: Optional[PaymentStatus] = None
    delivery_notes: Optional[str] = None
    courier_info: Optional[Dict[str, Any]] = None

class OrderResponse(OrderBase):
    id: int
    user_id: int
    order_number: str
    status: OrderStatus
    subtotal: float
    discount: float
    shipping_fee: float
    total: float
    payment_status: PaymentStatus
    shipping_address: Dict[str, Any]
    courier_info: Optional[Dict[str, Any]] = None
    created_at: datetime
    confirmed_at: Optional[datetime] = None
    shipped_at: Optional[datetime] = None
    delivered_at: Optional[datetime] = None
    cancelled_at: Optional[datetime] = None
    items: List['OrderItemResponse'] = []

# Order Item schemas
class OrderItemResponse(BaseSchema):
    id: int
    order_id: int
    variant_id: int
    product_snapshot: Dict[str, Any]
    variant_snapshot: Dict[str, Any]
    quantity: int
    price: float
    total: float

# Review schemas
class ReviewBase(BaseSchema):
    rating: int
    comment: Optional[str] = None

    @validator('rating')
    def validate_rating(cls, v):
        if v < 1 or v > 5:
            raise ValueError('Rating must be between 1 and 5')
        return v

class ReviewCreate(ReviewBase):
    product_id: int
    order_id: int

class ReviewUpdate(BaseSchema):
    rating: Optional[int] = None
    comment: Optional[str] = None

class ReviewResponse(ReviewBase):
    id: int
    user_id: int
    product_id: int
    order_id: int
    is_approved: bool
    created_at: datetime
    user: UserResponse

# Search and Filter schemas
class ProductFilter(BaseSchema):
    category_id: Optional[int] = None
    brand: Optional[str] = None
    min_price: Optional[float] = None
    max_price: Optional[float] = None
    size: Optional[str] = None
    color: Optional[str] = None
    tags: Optional[List[str]] = None
    in_stock: Optional[bool] = None
    sort_by: Optional[str] = "newest"  # newest, price_low, price_high, rating
    page: int = 1
    limit: int = 20

# Dashboard schemas
class DashboardStats(BaseSchema):
    total_orders: int
    total_revenue: float
    total_products: int
    total_customers: int
    recent_orders: List[OrderResponse]
    top_products: List[Dict[str, Any]]
    low_stock_products: List[Dict[str, Any]]

# Update forward references
CategoryResponse.model_rebuild()
ProductResponse.model_rebuild()
OrderResponse.model_rebuild()
