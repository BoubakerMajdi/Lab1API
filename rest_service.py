from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.orm import Session
from pydantic import BaseModel, field_validator, Field
from typing import List, Optional
from models import Product, get_db

app = FastAPI(
    title="DataMart Inventory API",
    description="RESTful API for product inventory management",
    version="1.0.0"
)


class ProductCreate(BaseModel):
    id: int = Field(..., gt=0, description="Unique product ID")
    name: str = Field(..., min_length=1, description="Product name")
    quantity: int = Field(..., ge=0, description="Stock quantity")
    price: float = Field(..., ge=0.0, description="Price per unit")

    @field_validator("quantity")
    @classmethod
    def validate_quantity(cls, v: int) -> int:
        if v < 0:
            raise ValueError("Quantity cannot be negative")
        return v

    @field_validator("price")
    @classmethod
    def validate_price(cls, v: float) -> float:
        if v < 0:
            raise ValueError("Price cannot be negative")
        return v


class ProductUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1)
    quantity: Optional[int] = Field(None, ge=0)
    price: Optional[float] = Field(None, ge=0.0)


class ProductOut(BaseModel):
    id: int
    name: str
    quantity: int
    price: float

    class Config:
        from_attributes = True


@app.get("/products", response_model=List[ProductOut], tags=["products"])
def read_products(db: Session = Depends(get_db)):
    """Get all products"""
    return db.query(Product).all()


@app.post("/products", response_model=ProductOut, status_code=status.HTTP_201_CREATED, tags=["products"])
def create_product(product: ProductCreate, db: Session = Depends(get_db)):
    """Create a new product"""
    if db.query(Product).filter(Product.id == product.id).first():
        raise HTTPException(
            status_code=400,
            detail="Product with this ID already exists"
        )
    db_product = Product(**product.model_dump())
    db.add(db_product)
    db.commit()
    db.refresh(db_product)
    return db_product


@app.get("/products/{id}", response_model=ProductOut, tags=["products"])
def read_product(id: int, db: Session = Depends(get_db)):
    """Get a single product by ID"""
    product = db.query(Product).filter(Product.id == id).first()
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")
    return product


@app.put("/products/{id}", response_model=ProductOut, tags=["products"])
def update_product(id: int, product_update: ProductUpdate, db: Session = Depends(get_db)):
    """Update a product (partial update)"""
    product = db.query(Product).filter(Product.id == id).first()
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")

    update_data = product_update.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(product, key, value)

    db.commit()
    db.refresh(product)
    return product


@app.delete("/products/{id}", status_code=status.HTTP_204_NO_CONTENT, tags=["products"])
def delete_product(id: int, db: Session = Depends(get_db)):
    """Delete a product"""
    product = db.query(Product).filter(Product.id == id).first()
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")
    db.delete(product)
    db.commit()
    return None