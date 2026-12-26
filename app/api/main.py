import uuid

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from prometheus_fastapi_instrumentator import Instrumentator

app = FastAPI(title="Order Booking API")
Instrumentator().instrument(app).expose(app)

PRODUCTS = [
    {"id": 1, "name": "Pizza", "price": 250},
    {"id": 2, "name": "Burger", "price": 120},
    {"id": 3, "name": "Pasta", "price": 180},
    {"id": 4, "name": "Sandwich", "price": 90},
    {"id": 5, "name": "Cold Coffee", "price": 110},
]


class OrderIn(BaseModel):
    product_id: int
    quantity: int = Field(gt=0)

    
@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/products")
def products():
    return PRODUCTS


@app.post("/orders")
def create_order(order: OrderIn):
    product = next((p for p in PRODUCTS if p["id"] == order.product_id), None)
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")
    return {
        "order_id": str(uuid.uuid4()),
        "product": product["name"],
        "quantity": order.quantity,
        "total": product["price"] * order.quantity,
        "status": "received",
    }