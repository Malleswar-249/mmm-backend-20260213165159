from pydantic import BaseModel, EmailStr, Field, condecimal, conint, confloat
from typing import List, Optional
import datetime
from decimal import Decimal

from app.models import UserRole, OrderStatus, PaymentStatus # Import enums from models

# Base Schemas
class UserBase(BaseModel):
    email: EmailStr = Field(..., description="User's email address")
    name: Optional[str] = Field(None, description="User's full name")
    phone: Optional[str] = Field(None, description="User's phone number")
    address: Optional[str] = Field(None, description="User's address")

class CategoryBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100, description="Category name")
    description: Optional[str] = Field(None, description="Category description")

class ProductBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255, description="Product name")
    description: Optional[str] = Field(None, description="Product description")
    price: condecimal(max_digits=10, decimal_places=2) = Field(..., gt=0, description="Product price")
    category_id: int = Field(..., description="ID of the product's category")
    rating: confloat(ge=0.0, le=5.0) = Field(0.0, description="Product rating (0.0 to 5.0)")
    stock: conint(ge=0) = Field(0, description="Available stock quantity")
    image_url: Optional[str] = Field(None, description="URL of the product image")

class CartItemBase(BaseModel):
    product_id: int = Field(..., description="ID of the product in the cart")
    quantity: conint(ge=1) = Field(1, description="Quantity of the product")

class OrderItemBase(BaseModel):
    product_id: int = Field(..., description="ID of the product in the order")
    quantity: conint(ge=1) = Field(..., description="Quantity of the product")

class PaymentBase(BaseModel):
    order_id: int = Field(..., description="ID of the associated order")
    amount: condecimal(max_digits=10, decimal_places=2) = Field(..., gt=0, description="Payment amount")
    currency: str = Field("USD", description="Currency of the payment")
    payment_method: Optional[str] = Field(None, description="Method of payment (e.g., 'credit_card', 'paypal')")

# Create Schemas
class UserCreate(UserBase):
    password: str = Field(..., min_length=6, description="User's password")
    role: UserRole = Field(UserRole.user, description="User's role")

class CategoryCreate(CategoryBase):
    pass

class ProductCreate(ProductBase):
    pass

class CartItemCreate(CartItemBase):
    pass

class OrderCreate(BaseModel):
    items: List[OrderItemBase] = Field(..., description="List of items in the order")

class PaymentCreate(PaymentBase):
    pass

# Update Schemas
class UserUpdate(BaseModel):
    name: Optional[str] = Field(None, description="User's full name")
    phone: Optional[str] = Field(None, description="User's phone number")
    address: Optional[str] = Field(None, description="User's address")

class ProductUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=255, description="Product name")
    description: Optional[str] = Field(None, description="Product description")
    price: Optional[condecimal(max_digits=10, decimal_places=2)] = Field(None, gt=0, description="Product price")
    category_id: Optional[int] = Field(None, description="ID of the product's category")
    rating: Optional[confloat(ge=0.0, le=5.0)] = Field(None, description="Product rating (0.0 to 5.0)")
    stock: Optional[conint(ge=0)] = Field(None, description="Available stock quantity")
    image_url: Optional[str] = Field(None, description="URL of the product image")

class CartItemUpdate(BaseModel):
    quantity: conint(ge=1) = Field(..., description="New quantity of the product")

class OrderUpdate(BaseModel):
    items: Optional[List[OrderItemBase]] = Field(None, description="List of items in the order")
    status: Optional[OrderStatus] = Field(None, description="New status of the order")

class PaymentVerify(BaseModel):
    payment_id: int = Field(..., description="ID of the payment to verify")
    transaction_id: str = Field(..., description="Transaction ID from payment gateway")

# Response Schemas
class UserResponse(UserBase):
    id: int = Field(..., description="Unique identifier of the user")
    role: UserRole = Field(..., description="User's role")
    created_at: datetime.datetime = Field(..., description="Timestamp of user creation")
    updated_at: datetime.datetime = Field(..., description="Timestamp of last update")

    class Config:
        from_attributes = True

class CategoryResponse(CategoryBase):
    id: int = Field(..., description="Unique identifier of the category")
    created_at: datetime.datetime = Field(..., description="Timestamp of category creation")
    updated_at: datetime.datetime = Field(..., description="Timestamp of last update")

    class Config:
        from_attributes = True

class ProductResponse(ProductBase):
    id: int = Field(..., description="Unique identifier of the product")
    created_at: datetime.datetime = Field(..., description="Timestamp of product creation")
    updated_at: datetime.datetime = Field(..., description="Timestamp of last update")
    category: CategoryResponse = Field(..., description="Associated category details")

    class Config:
        from_attributes = True

class CartItemProductResponse(BaseModel):
    id: int
    name: str
    description: Optional[str]
    price: condecimal(max_digits=10, decimal_places=2)
    image_url: Optional[str]
    stock: conint(ge=0)

    class Config:
        from_attributes = True

class CartItemResponse(CartItemBase):
    id: int = Field(..., description="Unique identifier of the cart item")
    user_id: int = Field(..., description="ID of the user who owns the cart item")
    product: CartItemProductResponse = Field(..., description="Details of the product in the cart")
    created_at: datetime.datetime = Field(..., description="Timestamp of cart item creation")
    updated_at: datetime.datetime = Field(..., description="Timestamp of last update")

    class Config:
        from_attributes = True

class OrderItemResponse(OrderItemBase):
    id: int = Field(..., description="Unique identifier of the order item")
    order_id: int = Field(..., description="ID of the associated order")
    product_name: str = Field(..., description="Name of the product")
    price: condecimal(max_digits=10, decimal_places=2) = Field(..., description="Price of the product at the time of order")
    subtotal: condecimal(max_digits=10, decimal_places=2) = Field(..., description="Subtotal for this order item")
    created_at: datetime.datetime = Field(..., description="Timestamp of order item creation")
    updated_at: datetime.datetime = Field(..., description="Timestamp of last update")

    class Config:
        from_attributes = True

class OrderResponse(BaseModel):
    id: int = Field(..., description="Unique identifier of the order")
    user_id: int = Field(..., description="ID of the user who placed the order")
    total_amount: condecimal(max_digits=10, decimal_places=2) = Field(..., description="Total amount of the order")
    status: OrderStatus = Field(..., description="Current status of the order")
    items: List[OrderItemResponse] = Field(..., description="List of items in the order")
    created_at: datetime.datetime = Field(..., description="Timestamp of order creation")
    updated_at: datetime.datetime = Field(..., description="Timestamp of last update")

    class Config:
        from_attributes = True

class PaymentResponse(PaymentBase):
    id: int = Field(..., description="Unique identifier of the payment")
    user_id: int = Field(..., description="ID of the user who made the payment")
    status: PaymentStatus = Field(..., description="Current status of the payment")
    transaction_id: Optional[str] = Field(None, description="Transaction ID from payment gateway")
    created_at: datetime.datetime = Field(..., description="Timestamp of payment creation")
    updated_at: datetime.datetime = Field(..., description="Timestamp of last update")

    class Config:
        from_attributes = True

# Auth Schemas
class AuthUserCreate(UserCreate):
    pass

class AuthUserLogin(BaseModel):
    email: EmailStr = Field(..., description="User's email address")
    password: str = Field(..., description="User's password")

class Token(BaseModel):
    access_token: str = Field(..., description="JWT access token")
    token_type: str = Field("bearer", description="Type of the token")

class TokenWithUser(Token):
    user: UserResponse = Field(..., description="Authenticated user details")

# Admin Stats
class AdminStatsResponse(BaseModel):
    total_users: int = Field(..., description="Total number of registered users")
    total_products: int = Field(..., description="Total number of products")
    total_categories: int = Field(..., description="Total number of categories")
    total_orders: int = Field(..., description="Total number of orders placed")
    total_revenue: condecimal(max_digits=12, decimal_places=2) = Field(..., description="Total revenue generated")
    pending_orders: int = Field(..., description="Number of orders with 'pending' status")
    completed_orders: int = Field(..., description="Number of orders with 'completed' status")

# Generic Message Response
class MessageResponse(BaseModel):
    message: str = Field(..., description="A descriptive message")