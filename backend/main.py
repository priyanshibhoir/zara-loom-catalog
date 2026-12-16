from pathlib import Path
from typing import Optional
from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from .database import get_connection, init_db

app = FastAPI(title="Zara & Loom Studio Catalog API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

init_db()

ADMIN_PASSCODE = "admin123"

BASE_DIR = Path(__file__).resolve().parent.parent
FRONTEND_DIR = BASE_DIR / "frontend"


class ProductCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=120)
    category: str = Field(..., min_length=2, max_length=60)
    price: int = Field(..., gt=0)
    description: str = Field(..., min_length=5, max_length=300)
    badge: Optional[str] = ""


class OrderCreate(BaseModel):
    customer_name: str = Field(..., min_length=2, max_length=100)
    phone: str = Field(..., min_length=6, max_length=30)
    city: str = Field(..., min_length=2, max_length=80)
    items_summary: str = Field(..., min_length=3, max_length=1000)
    total_amount: int = Field(..., gt=0)


class OrderStatusUpdate(BaseModel):
    status: str = Field(..., pattern="^(New Order|Dispatched|Delivered)$")


def verify_admin(x_admin_code: Optional[str] = Header(None)):
    if x_admin_code != ADMIN_PASSCODE:
        raise HTTPException(status_code=401, detail="Invalid admin passcode")


# --- Frontend Page Routes ---
@app.get("/")
def serve_storefront():
    return FileResponse(FRONTEND_DIR / "index.html")


@app.get("/admin")
def serve_admin():
    return FileResponse(FRONTEND_DIR / "admin.html")


# --- Public Storefront APIs ---
@app.get("/api/products")
def get_products():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM products ORDER BY id DESC").fetchall()
    conn.close()
    return [dict(row) for row in rows]


@app.post("/api/orders")
def create_order(payload: OrderCreate):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        INSERT INTO orders (customer_name, phone, city, items_summary, total_amount, status)
        VALUES (?, ?, ?, ?, ?, 'New Order')
        """,
        (
            payload.customer_name.strip(),
            payload.phone.strip(),
            payload.city.strip(),
            payload.items_summary.strip(),
            payload.total_amount,
        ),
    )
    conn.commit()
    new_id = cursor.lastrowid
    conn.close()

    return {
        "message": "Order placed successfully!",
        "order_code": f"ZL-{2000 + new_id}",
    }


# --- Protected Owner Admin APIs ---
@app.post("/api/admin/products", dependencies=[Depends(verify_admin)])
def add_product(payload: ProductCreate):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        INSERT INTO products (name, category, price, description, badge, in_stock)
        VALUES (?, ?, ?, ?, ?, 1)
        """,
        (
            payload.name.strip(),
            payload.category.strip(),
            payload.price,
            payload.description.strip(),
            (payload.badge or "").strip(),
        ),
    )
    conn.commit()
    new_id = cursor.lastrowid
    conn.close()
    return {"message": "Product added", "id": new_id}


@app.patch("/api/admin/products/{product_id}/toggle-stock", dependencies=[Depends(verify_admin)])
def toggle_product_stock(product_id: int):
    conn = get_connection()
    row = conn.execute("SELECT in_stock FROM products WHERE id = ?", (product_id,)).fetchone()
    if not row:
        conn.close()
        raise HTTPException(status_code=404, detail="Product not found")

    new_stock = 0 if row["in_stock"] == 1 else 1
    conn.execute("UPDATE products SET in_stock = ? WHERE id = ?", (new_stock, product_id))
    conn.commit()
    conn.close()
    return {"message": "Stock updated", "in_stock": new_stock}


@app.delete("/api/admin/products/{product_id}", dependencies=[Depends(verify_admin)])
def delete_product(product_id: int):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM products WHERE id = ?", (product_id,))
    conn.commit()
    deleted = cursor.rowcount
    conn.close()
    if deleted == 0:
        raise HTTPException(status_code=404, detail="Product not found")
    return {"message": "Product deleted"}


@app.get("/api/admin/orders", dependencies=[Depends(verify_admin)])
def get_orders():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM orders ORDER BY id DESC").fetchall()
    conn.close()
    return [
        {
            "id": row["id"],
            "order_code": f"ZL-{2000 + row['id']}",
            "customer_name": row["customer_name"],
            "phone": row["phone"],
            "city": row["city"],
            "items_summary": row["items_summary"],
            "total_amount": row["total_amount"],
            "status": row["status"],
            "created_at": row["created_at"],
        }
        for row in rows
    ]


@app.patch("/api/admin/orders/{order_id}", dependencies=[Depends(verify_admin)])
def update_order_status(order_id: int, payload: OrderStatusUpdate):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE orders SET status = ? WHERE id = ?", (payload.status, order_id))
    conn.commit()
    updated = cursor.rowcount
    conn.close()
    if updated == 0:
        raise HTTPException(status_code=404, detail="Order not found")
    return {"message": "Order status updated"}


app.mount("/static", StaticFiles(directory=FRONTEND_DIR), name="static")