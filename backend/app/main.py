from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from app.database import engine, Base, get_db
from app.routers.endpoints import router
from app.models import User, UserRole
from app.security import get_password_hash

app = FastAPI(
    title="MMM E-commerce API",
    description="Backend API for the MMM E-commerce application",
    version="1.0.0",
)

# CORS Middleware
origins = [
    "http://localhost",
    "http://localhost:3000", # Frontend URL
    "http://localhost:5173", # Vite default
    "*" # For development, restrict in production
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

@app.on_event("startup")
async def startup_event():
    # Create all database tables if they don't exist
    Base.metadata.create_all(bind=engine)
    print("Database tables created (if not existing).")

    # Ensure an admin user exists for initial setup/seeding
    db: Session = next(get_db())
    admin_user = db.query(User).filter(User.email == "admin@example.com").first()
    if not admin_user:
        print("Creating initial admin user...")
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
        print("Initial admin user created: admin@example.com / adminpassword")
    db.close()

app.include_router(router)

@app.get("/", tags=["Root"])
async def read_root():
    return {"message": "Welcome to MMM E-commerce API! Visit /docs for API documentation."}