import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "catalog.db"


def get_connection():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            category TEXT NOT NULL,
            price INTEGER NOT NULL,
            description TEXT NOT NULL,
            badge TEXT DEFAULT '',
            in_stock INTEGER DEFAULT 1,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
        """
    )

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_name TEXT NOT NULL,
            phone TEXT NOT NULL,
            city TEXT NOT NULL,
            items_summary TEXT NOT NULL,
            total_amount INTEGER NOT NULL,
            status TEXT DEFAULT 'New Order',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
        """
    )

    # Seed initial demo products if table is empty
    count = cursor.execute("SELECT COUNT(*) FROM products").fetchone()[0]
    if count == 0:
        seed_products = [
            (
                "Handloom Mulmul Cotton Saree",
                "Apparel",
                2499,
                "Breathable pure Bengal mulmul saree with hand-woven zari border and blouse piece.",
                "Bestseller",
                1,
            ),
            (
                "Artisan Brass Jhumka Set",
                "Jewelry",
                899,
                "Lightweight antique gold-finish handcrafted jhumkas with pearl drops.",
                "Trending",
                1,
            ),
            (
                "Block-Print Linen Co-ord Set",
                "Apparel",
                1899,
                "Two-piece relaxed fit tunic and trouser set dyed with natural indigo.",
                "New Arrival",
                1,
            ),
            (
                "Saffron & Rose Clay Glow Mask",
                "Skincare",
                649,
                "Small-batch Ayurvedic French pink clay mask infused with Kashmiri saffron.",
                "Organic",
                1,
            ),
            (
                "Handcrafted Jute & Leather Tote",
                "Accessories",
                1499,
                "Spacious everyday laptop and travel tote with padded sleeve and brass zip.",
                "Limited",
                1,
            ),
            (
                "Festive Soy Wax Candle Gift Box",
                "Home Decor",
                799,
                "Set of 3 hand-poured sandalwood, jasmine, and vanilla aromatherapy candles.",
                "Gift Pick",
                1,
            ),
        ]
        cursor.executemany(
            """
            INSERT INTO products (name, category, price, description, badge, in_stock)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            seed_products,
        )

    conn.commit()
    conn.close()