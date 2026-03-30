import sqlite3

def get_db():
    conn = sqlite3.connect("shop.db")
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    c = conn.cursor()

    c.execute("""CREATE TABLE IF NOT EXISTS products (
        id INTEGER PRIMARY KEY,
        name TEXT,
        category TEXT,
        price REAL,
        description TEXT,
        stock INTEGER
    )""")

    c.execute("""CREATE TABLE IF NOT EXISTS orders (
        id INTEGER PRIMARY KEY,
        order_id TEXT UNIQUE,
        customer_name TEXT,
        product_name TEXT,
        status TEXT,
        estimated_delivery TEXT
    )""")

    # Sample products
    products = [
        (1, "Wireless Earbuds", "Electronics", 799, "Bluetooth 5.0, 20hr battery", 50),
        (2, "Cotton T-Shirt", "Clothing", 399, "100% cotton, available in 5 colors", 200),
        (3, "Yoga Mat", "Fitness", 599, "Non-slip, 6mm thick", 80),
        (4, "Stainless Steel Bottle", "Kitchen", 349, "1L, keeps cold 24hr", 120),
        (5, "Desk Lamp", "Home", 899, "LED, adjustable brightness", 60),
        (6, "Running Shoes", "Footwear", 1299, "Lightweight, breathable mesh", 40),
        (7, "Notebook Set", "Stationery", 199, "Pack of 3, ruled pages", 300),
        (8, "Phone Stand", "Accessories", 249, "Adjustable, foldable", 150),
        (9, "Face Wash", "Beauty", 299, "Neem & tulsi, 100ml", 90),
        (10, "Backpack", "Bags", 999, "15L, waterproof, laptop sleeve", 70),
    ]
    c.executemany("INSERT OR IGNORE INTO products VALUES (?,?,?,?,?,?)", products)

    # Sample orders
    orders = [
        (1, "ORD1001", "Rahul Sharma", "Wireless Earbuds", "Out for Delivery", "Today by 8 PM"),
        (2, "ORD1002", "Priya Patel", "Yoga Mat", "Shipped", "Tomorrow, Dec 20"),
        (3, "ORD1003", "Amit Kumar", "Backpack", "Processing", "Dec 22-23"),
        (4, "ORD1004", "Sneha Reddy", "Desk Lamp", "Delivered", "Delivered on Dec 15"),
        (5, "ORD1005", "Vikram Singh", "Running Shoes", "Cancelled", "Order Cancelled"),
    ]
    c.executemany("INSERT OR IGNORE INTO orders VALUES (?,?,?,?,?,?)", orders)

    conn.commit()
    conn.close()
