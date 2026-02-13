from fastapi import APIRouter, Depends, HTTPException, status, Response
from sqlalchemy.orm import Session
from sqlalchemy import func # Added for admin stats
from typing import List, Optional
from decimal import Decimal

from app.database import get_db
from app.models import User, Product, Category, CartItem, Order, OrderItem, Payment, UserRole, OrderStatus, PaymentStatus
from app.schemas import (
    AuthUserCreate, AuthUserLogin, TokenWithUser, UserResponse, UserUpdate,
    ProductCreate, ProductUpdate, ProductResponse,
    CategoryCreate, CategoryResponse,
    CartItemCreate, CartItemUpdate, CartItemResponse, CartItemProductResponse,
    OrderCreate, OrderUpdate, OrderResponse, OrderItemBase, OrderItemResponse,
    PaymentCreate, PaymentVerify, PaymentResponse,
    AdminStatsResponse, MessageResponse
)
from app.security import get_password_hash, verify_password, create_access_token, get_current_user, get_current_admin_user

router = APIRouter(prefix="/api", tags=["API Endpoints"])

# Helper to convert SQLAlchemy model to Pydantic schema
def _get_product_response(db_product: Product) -> ProductResponse:
    return ProductResponse(
        id=db_product.id,
        name=db_product.name,
        description=db_product.description,
        price=db_product.price,
        category_id=db_product.category_id,
        rating=db_product.rating,
        stock=db_product.stock,
        image_url=db_product.image_url,
        created_at=db_product.created_at,
        updated_at=db_product.updated_at,
        category=CategoryResponse.model_validate(db_product.category)
    )

def _get_cart_item_response(db_cart_item: CartItem) -> CartItemResponse:
    return CartItemResponse(
        id=db_cart_item.id,
        user_id=db_cart_item.user_id,
        product_id=db_cart_item.product_id,
        quantity=db_cart_item.quantity,
        created_at=db_cart_item.created_at,
        updated_at=db_cart_item.updated_at,
        product=CartItemProductResponse.model_validate(db_cart_item.product)
    )

# --- Authentication Endpoints ---

@router.post("/signup", response_model=TokenWithUser, status_code=status.HTTP_201_CREATED)
async def signup_user(
    user_data: AuthUserCreate, db: Session = Depends(get_db)
):
    """Register a new user."""
    db_user = db.query(User).filter(User.email == user_data.email).first()
    if db_user:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email already registered")

    hashed_password = get_password_hash(user_data.password)
    db_user = User(
        email=user_data.email,
        hashed_password=hashed_password,
        name=user_data.name,
        phone=user_data.phone,
        role=user_data.role,
        address=user_data.address
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)

    access_token = create_access_token(data={"sub": str(db_user.id), "role": db_user.role.value})
    return {"access_token": access_token, "token_type": "bearer", "user": UserResponse.model_validate(db_user)}

@router.post("/login", response_model=TokenWithUser)
async def login_for_access_token(
    user_data: AuthUserLogin, db: Session = Depends(get_db)
):
    """Authenticate user and return JWT token."""
    user = db.query(User).filter(User.email == user_data.email).first()
    if not user or not verify_password(user_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token = create_access_token(data={"sub": str(user.id), "role": user.role.value})
    return {"access_token": access_token, "token_type": "bearer", "user": UserResponse.model_validate(user)}

# --- Product Endpoints ---

@router.get("/products", response_model=List[ProductResponse])
async def list_products(
    skip: int = 0, limit: int = 100, db: Session = Depends(get_db)
):
    """Retrieve a list of all products."""
    products = db.query(Product).offset(skip).limit(limit).all()
    return [_get_product_response(p) for p in products]

@router.get("/products/{product_id}", response_model=ProductResponse)
async def get_product(
    product_id: int, db: Session = Depends(get_db)
):
    """Retrieve a single product by its ID."""
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")
    return _get_product_response(product)

@router.post("/products", response_model=ProductResponse, status_code=status.HTTP_201_CREATED)
async def create_product(
    product_data: ProductCreate, db: Session = Depends(get_db), current_admin: User = Depends(get_current_admin_user)
):
    """Create a new product (Admin only)."""
    category = db.query(Category).filter(Category.id == product_data.category_id).first()
    if not category:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Category not found")

    db_product = Product(**product_data.model_dump())
    db.add(db_product)
    db.commit()
    db.refresh(db_product)
    return _get_product_response(db_product)

@router.put("/products/{product_id}", response_model=ProductResponse)
async def update_product(
    product_id: int, product_data: ProductUpdate, db: Session = Depends(get_db), current_admin: User = Depends(get_current_admin_user)
):
    """Update an existing product (Admin only)."""
    db_product = db.query(Product).filter(Product.id == product_id).first()
    if not db_product:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")

    if product_data.category_id:
        category = db.query(Category).filter(Category.id == product_data.category_id).first()
        if not category:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Category not found")

    for key, value in product_data.model_dump(exclude_unset=True).items():
        setattr(db_product, key, value)

    db.add(db_product)
    db.commit()
    db.refresh(db_product)
    return _get_product_response(db_product)

@router.delete("/products/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_product(
    product_id: int, db: Session = Depends(get_db), current_admin: User = Depends(get_current_admin_user)
):
    """Delete a product (Admin only)."""
    db_product = db.query(Product).filter(Product.id == product_id).first()
    if not db_product:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")

    db.delete(db_product)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)

# --- Category Endpoints ---

@router.get("/categories", response_model=List[CategoryResponse])
async def list_categories(
    skip: int = 0, limit: int = 100, db: Session = Depends(get_db)
):
    """Retrieve a list of all product categories."""
    categories = db.query(Category).offset(skip).limit(limit).all()
    return [CategoryResponse.model_validate(c) for c in categories]

@router.post("/categories", response_model=CategoryResponse, status_code=status.HTTP_201_CREATED)
async def create_category(
    category_data: CategoryCreate, db: Session = Depends(get_db), current_admin: User = Depends(get_current_admin_user)
):
    """Create a new product category (Admin only)."""
    db_category = db.query(Category).filter(Category.name == category_data.name).first()
    if db_category:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Category with this name already exists")

    db_category = Category(**category_data.model_dump())
    db.add(db_category)
    db.commit()
    db.refresh(db_category)
    return CategoryResponse.model_validate(db_category)

# --- Cart Endpoints ---

@router.get("/cart", response_model=List[CartItemResponse])
async def get_user_cart(
    current_user: User = Depends(get_current_user), db: Session = Depends(get_db)
):
    """Retrieve the current user's shopping cart."""
    cart_items = db.query(CartItem).filter(CartItem.user_id == current_user.id).all()
    return [_get_cart_item_response(item) for item in cart_items]

@router.post("/cart", response_model=CartItemResponse, status_code=status.HTTP_201_CREATED)
async def add_item_to_cart(
    item_data: CartItemCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)
):
    """Add a product to the current user's cart or update its quantity."""
    product = db.query(Product).filter(Product.id == item_data.product_id).first()
    if not product:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")

    db_cart_item = db.query(CartItem).filter(
        CartItem.user_id == current_user.id,
        CartItem.product_id == item_data.product_id
    ).first()

    if db_cart_item:
        new_quantity = db_cart_item.quantity + item_data.quantity
        if product.stock < new_quantity:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Not enough stock available. Max quantity for {product.name} is {product.stock}")
        db_cart_item.quantity = new_quantity
    else:
        if product.stock < item_data.quantity:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Not enough stock available. Max quantity for {product.name} is {product.stock}")
        db_cart_item = CartItem(
            user_id=current_user.id,
            product_id=item_data.product_id,
            quantity=item_data.quantity
        )
        db.add(db_cart_item)
    db.commit()
    db.refresh(db_cart_item)
    return _get_cart_item_response(db_cart_item)

@router.put("/cart/{product_id}", response_model=CartItemResponse)
async def update_cart_item_quantity(
    product_id: int, item_data: CartItemUpdate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)
):
    """Update the quantity of a specific product in the user's cart."""
    db_cart_item = db.query(CartItem).filter(
        CartItem.user_id == current_user.id,
        CartItem.product_id == product_id
    ).first()

    if not db_cart_item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Item not found in cart")

    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found") # Should not happen if cart item exists
    if product.stock < item_data.quantity:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Not enough stock available. Max quantity for {product.name} is {product.stock}")

    db_cart_item.quantity = item_data.quantity
    db.add(db_cart_item)
    db.commit()
    db.refresh(db_cart_item)
    return _get_cart_item_response(db_cart_item)

@router.delete("/cart/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
async def remove_item_from_cart(
    product_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)
):
    """Remove a product from the current user's cart."""
    db_cart_item = db.query(CartItem).filter(
        CartItem.user_id == current_user.id,
        CartItem.product_id == product_id
    ).first()

    if not db_cart_item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Item not found in cart")

    db.delete(db_cart_item)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)

# --- Order Endpoints ---

@router.get("/orders", response_model=List[OrderResponse])
async def list_user_orders(
    current_user: User = Depends(get_current_user), db: Session = Depends(get_db)
):
    """Retrieve a list of all orders for the current user."""
    orders = db.query(Order).filter(Order.user_id == current_user.id).all()
    return [OrderResponse.model_validate(o) for o in orders]

@router.get("/orders/{order_id}", response_model=OrderResponse)
async def get_order(
    order_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)
):
    """Retrieve a single order by its ID for the current user."""
    order = db.query(Order).filter(Order.id == order_id, Order.user_id == current_user.id).first()
    if not order:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found or not owned by user")
    return OrderResponse.model_validate(order)

@router.post("/orders", response_model=OrderResponse, status_code=status.HTTP_201_CREATED)
async def create_order(
    order_data: OrderCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)
):
    """Create a new order from the current user's cart or provided items."""
    if not order_data.items:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Order must contain items")

    total_amount = Decimal('0.00')
    order_items_list = []
    products_to_update = {}

    for item_in in order_data.items:
        product = db.query(Product).filter(Product.id == item_in.product_id).first()
        if not product:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Product with ID {item_in.product_id} not found")
        if product.stock < item_in.quantity:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Not enough stock for product {product.name}. Available: {product.stock}, Requested: {item_in.quantity}")

        subtotal = product.price * item_in.quantity
        total_amount += subtotal
        order_items_list.append(OrderItem(
            product_id=product.id,
            product_name=product.name,
            price=product.price,
            quantity=item_in.quantity,
            subtotal=subtotal
        ))
        products_to_update[product.id] = product

    db_order = Order(
        user_id=current_user.id,
        total_amount=total_amount,
        status=OrderStatus.pending,
        items=order_items_list
    )
    db.add(db_order)
    db.flush() # To get order.id for order_items

    # Deduct stock and clear cart items if order was from cart
    for item_in in order_data.items:
        product = products_to_update[item_in.product_id]
        product.stock -= item_in.quantity
        db.add(product)

        # Optionally, remove items from cart if they were ordered
        cart_item = db.query(CartItem).filter(
            CartItem.user_id == current_user.id,
            CartItem.product_id == item_in.product_id
        ).first()
        if cart_item:
            db.delete(cart_item)

    db.commit()
    db.refresh(db_order)
    return OrderResponse.model_validate(db_order)

@router.put("/orders/{order_id}", response_model=OrderResponse)
async def update_order(
    order_id: int, order_data: OrderUpdate, current_admin: User = Depends(get_current_admin_user), db: Session = Depends(get_db)
):
    """Update an existing order (Admin only)."""
    db_order = db.query(Order).filter(Order.id == order_id).first()
    if not db_order:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")

    if order_data.status:
        db_order.status = order_data.status

    if order_data.items is not None:
        # This is a complex update, typically not allowed for completed orders.
        # For simplicity, we'll replace items, but in a real app, this needs careful logic.
        if db_order.status != OrderStatus.pending:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Cannot modify items of a non-pending order")

        # Revert old stock
        for old_item in db_order.items:
            product = db.query(Product).filter(Product.id == old_item.product_id).first()
            if product: product.stock += old_item.quantity

        # Clear existing items
        db.query(OrderItem).filter(OrderItem.order_id == order_id).delete()
        db.flush()

        new_total_amount = Decimal('0.00')
        new_order_items_list = []
        for item_in in order_data.items:
            product = db.query(Product).filter(Product.id == item_in.product_id).first()
            if not product:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Product with ID {item_in.product_id} not found")
            if product.stock < item_in.quantity:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Not enough stock for product {product.name}. Available: {product.stock}, Requested: {item_in.quantity}")

            subtotal = product.price * item_in.quantity
            new_total_amount += subtotal
            new_order_items_list.append(OrderItem(
                product_id=product.id,
                product_name=product.name,
                price=product.price,
                quantity=item_in.quantity,
                subtotal=subtotal,
                order_id=db_order.id # Associate with the current order
            ))
            product.stock -= item_in.quantity # Deduct new stock
            db.add(product)

        db_order.items = new_order_items_list
        db_order.total_amount = new_total_amount

    db.add(db_order)
    db.commit()
    db.refresh(db_order)
    return OrderResponse.model_validate(db_order)

# --- Payment Endpoints ---

@router.post("/payments", response_model=PaymentResponse, status_code=status.HTTP_201_CREATED)
async def create_payment(
    payment_data: PaymentCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)
):
    """Initiate a new payment for an order."""
    order = db.query(Order).filter(Order.id == payment_data.order_id, Order.user_id == current_user.id).first()
    if not order:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found or not owned by user")
    if order.total_amount != payment_data.amount:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Payment amount does not match order total")
    if order.status != OrderStatus.pending:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Cannot process payment for a non-pending order")

    db_payment = Payment(
        order_id=payment_data.order_id,
        user_id=current_user.id,
        amount=payment_data.amount,
        currency=payment_data.currency,
        payment_method=payment_data.payment_method,
        status=PaymentStatus.pending # Initial status
    )
    db.add(db_payment)
    db.commit()
    db.refresh(db_payment)
    return PaymentResponse.model_validate(db_payment)

@router.post("/payments/verify", response_model=PaymentResponse)
async def verify_payment(
    verify_data: PaymentVerify, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)
):
    """Verify a payment transaction and update order status."""
    db_payment = db.query(Payment).filter(Payment.id == verify_data.payment_id, Payment.user_id == current_user.id).first()
    if not db_payment:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Payment not found or not owned by user")
    if db_payment.status != PaymentStatus.pending:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Payment already processed or not pending")

    # Simulate external payment gateway verification
    # In a real application, this would involve calling a payment gateway API
    is_verified_successfully = True # Placeholder for actual verification logic

    if is_verified_successfully:
        db_payment.status = PaymentStatus.succeeded
        db_payment.transaction_id = verify_data.transaction_id
        db_payment.order.status = OrderStatus.completed # Update associated order status
    else:
        db_payment.status = PaymentStatus.failed

    db.add(db_payment)
    db.add(db_payment.order)
    db.commit()
    db.refresh(db_payment)
    return PaymentResponse.model_validate(db_payment)

# --- Profile Endpoints ---

@router.get("/profile", response_model=UserResponse)
async def get_user_profile(
    current_user: User = Depends(get_current_user)
):
    """Retrieve the profile of the current authenticated user."""
    return UserResponse.model_validate(current_user)

@router.put("/profile", response_model=UserResponse)
async def update_user_profile(
    user_data: UserUpdate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)
):
    """Update the profile of the current authenticated user."""
    for key, value in user_data.model_dump(exclude_unset=True).items():
        setattr(current_user, key, value)

    db.add(current_user)
    db.commit()
    db.refresh(current_user)
    return UserResponse.model_validate(current_user)

# --- Admin Endpoints ---

@router.get("/admin/stats", response_model=AdminStatsResponse)
async def get_admin_stats(
    current_admin: User = Depends(get_current_admin_user), db: Session = Depends(get_db)
):
    """Retrieve administrative statistics (Admin only)."""
    total_users = db.query(User).count()
    total_products = db.query(Product).count()
    total_categories = db.query(Category).count()
    total_orders = db.query(Order).count()
    total_revenue = db.query(func.sum(Order.total_amount)).scalar() or Decimal('0.00')
    pending_orders = db.query(Order).filter(Order.status == OrderStatus.pending).count()
    completed_orders = db.query(Order).filter(Order.status == OrderStatus.completed).count()

    return AdminStatsResponse(
        total_users=total_users,
        total_products=total_products,
        total_categories=total_categories,
        total_orders=total_orders,
        total_revenue=total_revenue,
        pending_orders=pending_orders,
        completed_orders=completed_orders
    )

@router.post("/seed", response_model=MessageResponse, status_code=status.HTTP_200_OK)
async def seed_database(
    db: Session = Depends(get_db), current_admin: User = Depends(get_current_admin_user)
):
    """Seed the database with initial data (Admin only)."""
    # Clear existing data (optional, for fresh seeding)
    db.query(Payment).delete()
    db.query(OrderItem).delete()
    db.query(Order).delete()
    db.query(CartItem).delete()
    db.query(Product).delete()
    db.query(Category).delete()
    db.query(User).filter(User.role != UserRole.admin).delete() # Keep initial admin if exists
    db.commit()

    # Create an admin user if not exists (handled in main.py startup, but good to ensure here too)
    admin_user = db.query(User).filter(User.email == "admin@example.com").first()
    if not admin_user:
        admin_user = User(
            email="admin@example.com",
            hashed_password=get_password_hash("adminpassword"),
            name="Admin User",
            phone="123-456-7890",
            role=UserRole.admin,
            address="123 Admin St"
        )
        db.add(admin_user)
        db.commit()
        db.refresh(admin_user)

    # Create categories
    category1 = Category(name="Electronics", description="Gadgets and electronic devices")
    category2 = Category(name="Books", description="Various genres of books")
    db.add_all([category1, category2])
    db.commit()
    db.refresh(category1)
    db.refresh(category2)

    # Create products
    product1 = Product(
        name="Laptop Pro", description="Powerful laptop for professionals", price=Decimal('1200.00'),
        category_id=category1.id, rating=4.5, stock=50, image_url="https://example.com/laptop.jpg"
    )
    product2 = Product(
        name="Smartphone X", description="Latest smartphone with advanced features", price=Decimal('800.00'),
        category_id=category1.id, rating=4.2, stock=100, image_url="https://example.com/smartphone.jpg"
    )
    product3 = Product(
        name="The Great Novel", description="A captivating story", price=Decimal('25.50'),
        category_id=category2.id, rating=4.8, stock=200, image_url="https://example.com/novel.jpg"
    )
    db.add_all([product1, product2, product3])
    db.commit()

    return MessageResponse(message="Database seeded successfully!")

@router.post("/init-demo", response_model=MessageResponse, status_code=status.HTTP_200_OK)
async def init_demo_data(
    db: Session = Depends(get_db), current_admin: User = Depends(get_current_admin_user)
):
    """Initialize demo data, including users, products, and orders (Admin only)."""
    # This endpoint can be similar to seed_database but might create more complex demo scenarios
    # For now, let's just call seed_database and add a regular user and some cart/order data.
    await seed_database(db, current_admin) # Ensure base data is there

    # Create a regular user
    demo_user = db.query(User).filter(User.email == "user@example.com").first()
    if not demo_user:
        demo_user = User(
            email="user@example.com",
            hashed_password=get_password_hash("userpassword"),
            name="Demo User",
            phone="987-654-3210",
            role=UserRole.user,
            address="456 Demo Ave"
        )
        db.add(demo_user)
        db.commit()
        db.refresh(demo_user)

    # Add items to demo user's cart
    product1 = db.query(Product).filter(Product.name == "Laptop Pro").first()
    product3 = db.query(Product).filter(Product.name == "The Great Novel").first()

    if product1 and product3:
        cart_item1 = CartItem(user_id=demo_user.id, product_id=product1.id, quantity=1)
        cart_item2 = CartItem(user_id=demo_user.id, product_id=product3.id, quantity=2)
        db.add_all([cart_item1, cart_item2])
        db.commit()

    # Create an order for the demo user
    if product1 and product3:
        order_items = [
            OrderItemBase(product_id=product1.id, quantity=1),
            OrderItemBase(product_id=product3.id, quantity=1)
        ]
        # This logic is duplicated from create_order, ideally refactor
        total_amount = Decimal('0.00')
        order_items_list = []
        for item_in in order_items:
            prod = db.query(Product).filter(Product.id == item_in.product_id).first()
            if prod:
                subtotal = prod.price * item_in.quantity
                total_amount += subtotal
                order_items_list.append(OrderItem(
                    product_id=prod.id,
                    product_name=prod.name,
                    price=prod.price,
                    quantity=item_in.quantity,
                    subtotal=subtotal
                ))
                prod.stock -= item_in.quantity # Deduct stock
                db.add(prod)

        if order_items_list:
            demo_order = Order(
                user_id=demo_user.id,
                total_amount=total_amount,
                status=OrderStatus.completed,
                items=order_items_list
            )
            db.add(demo_order)
            db.commit()

    return MessageResponse(message="Demo data initialized successfully!")