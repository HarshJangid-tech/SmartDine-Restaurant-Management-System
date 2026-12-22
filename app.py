
from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
import sqlite3
import json
from pathlib import Path
from datetime import datetime
from io import BytesIO
import qrcode
from flask import send_file

app = Flask(__name__)
app.secret_key = "smartdine-demo-secret-key"
DB_PATH = Path(__file__).with_name("smartdine.db")

RESTAURANTS = {
    "demo-restaurant": {
        "id": 1,
        "name": "SmartDine Demo Restaurant",
        "tagline": "A smarter dining experience",
        "wifi": "SmartDine_Guest",
        "tables": 30,
        "menu": [
            {"id": 1, "name": "Paneer Tikka", "category": "Starters", "price": 220, "description": "Smoky paneer with spices"},
            {"id": 2, "name": "Veg Spring Rolls", "category": "Starters", "price": 160, "description": "Crispy vegetable rolls"},
            {"id": 3, "name": "Butter Paneer Masala", "category": "Main Course", "price": 280, "description": "Paneer in creamy tomato gravy"},
            {"id": 4, "name": "Dal Makhani", "category": "Main Course", "price": 240, "description": "Slow-cooked black lentils"},
            {"id": 5, "name": "Veg Biryani", "category": "Main Course", "price": 210, "description": "Fragrant vegetable rice"},
            {"id": 6, "name": "Butter Naan", "category": "Breads", "price": 55, "description": "Soft naan with butter"},
            {"id": 7, "name": "Masala Chaas", "category": "Drinks", "price": 60, "description": "Chilled spiced buttermilk"},
            {"id": 8, "name": "Chocolate Brownie", "category": "Desserts", "price": 130, "description": "Warm chocolate brownie"}
        ]
    },
    "royal-kitchen": {
        "id": 2,
        "name": "Royal Kitchen",
        "tagline": "Taste the royal tradition",
        "wifi": "RoyalKitchen_Guest",
        "tables": 25,
        "menu": [
            {"id": 1, "name": "Hara Bhara Kebab", "category": "Starters", "price": 180, "description": "Spinach and peas kebab"},
            {"id": 2, "name": "Malai Kofta", "category": "Main Course", "price": 290, "description": "Creamy kofta curry"},
            {"id": 3, "name": "Shahi Paneer", "category": "Main Course", "price": 310, "description": "Rich royal paneer gravy"},
            {"id": 4, "name": "Jeera Rice", "category": "Main Course", "price": 150, "description": "Fragrant cumin rice"},
            {"id": 5, "name": "Tandoori Roti", "category": "Breads", "price": 35, "description": "Fresh tandoori roti"},
            {"id": 6, "name": "Sweet Lassi", "category": "Drinks", "price": 90, "description": "Traditional sweet lassi"},
            {"id": 7, "name": "Gulab Jamun", "category": "Desserts", "price": 100, "description": "Classic Indian dessert"}
        ]
    }
}

STATUSES = {"Received", "Preparing", "Ready", "Served", "Waiter Requested"}


def db():
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    return con


def init_db():
    with db() as con:
        con.execute("""
            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                restaurant_slug TEXT NOT NULL DEFAULT 'demo-restaurant',
                table_no INTEGER NOT NULL,
                customer_name TEXT DEFAULT '',
                items TEXT NOT NULL,
                total REAL NOT NULL DEFAULT 0,
                status TEXT NOT NULL DEFAULT 'Received',
                waiter_called INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL
            )
        """)
        columns = [row["name"] for row in con.execute("PRAGMA table_info(orders)")]
        if "restaurant_slug" not in columns:
            con.execute("ALTER TABLE orders ADD COLUMN restaurant_slug TEXT NOT NULL DEFAULT 'demo-restaurant'")
        con.execute("CREATE INDEX IF NOT EXISTS idx_orders_restaurant ON orders(restaurant_slug)")


def get_restaurant(slug):
    return RESTAURANTS.get(slug)


def restaurant_or_404(slug):
    restaurant = get_restaurant(slug)
    if restaurant is None:
        return None
    return restaurant


@app.route("/")
def home():
    return render_template("restaurants.html", restaurants=RESTAURANTS)


@app.route("/explore")
def explore():
    """Central demo hub: evaluators can discover every major feature here."""
    return render_template("explore.html", restaurants=RESTAURANTS)


@app.route("/r/<slug>")
def restaurant_home(slug):
    restaurant = restaurant_or_404(slug)
    if not restaurant:
        return "Restaurant not found", 404
    try:
        table_no = max(1, min(restaurant["tables"], int(request.args.get("table", 1))))
    except (ValueError, TypeError):
        table_no = 1
    return render_template(
        "index.html",
        menu=restaurant["menu"],
        table_no=table_no,
        restaurant=restaurant,
        restaurant_slug=slug
    )


@app.post("/r/<slug>/order")
def place_order(slug):
    restaurant = restaurant_or_404(slug)
    if not restaurant:
        return jsonify({"ok": False, "message": "Restaurant not found"}), 404

    data = request.get_json(silent=True) or {}
    items = data.get("items", [])
    customer = str(data.get("customer", ""))[:60]

    try:
        table_no = max(1, min(restaurant["tables"], int(data.get("table", 1))))
    except (TypeError, ValueError):
        table_no = 1

    clean = []
    total = 0

    for item in items:
        try:
            product = next(p for p in restaurant["menu"] if p["id"] == int(item["id"]))
            qty = max(1, min(20, int(item["qty"])))
            clean.append({
                "name": product["name"],
                "qty": qty,
                "price": product["price"]
            })
            total += product["price"] * qty
        except (StopIteration, KeyError, TypeError, ValueError):
            continue

    if not clean:
        return jsonify({"ok": False, "message": "Your cart is empty."}), 400

    with db() as con:
        cur = con.execute("""
            INSERT INTO orders
            (restaurant_slug, table_no, customer_name, items, total, status, created_at)
            VALUES (?, ?, ?, ?, ?, 'Received', ?)
        """, (
            slug,
            table_no,
            customer,
            json.dumps(clean),
            total,
            datetime.now().strftime("%d %b %Y, %I:%M %p")
        ))
        order_id = cur.lastrowid

    return jsonify({
        "ok": True,
        "order_id": order_id,
        "total": total,
        "track_url": url_for("track", order_id=order_id)
    })


@app.route("/track/<int:order_id>")
def track(order_id):
    with db() as con:
        order = con.execute(
            "SELECT * FROM orders WHERE id=?",
            (order_id,)
        ).fetchone()

    if not order:
        return "Order not found", 404

    return render_template(
        "track.html",
        order=order,
        items=json.loads(order["items"]),
        restaurant=get_restaurant(order["restaurant_slug"])
    )


@app.route("/r/<slug>/waiter")
def waiter(slug):
    restaurant = restaurant_or_404(slug)
    if not restaurant:
        return "Restaurant not found", 404

    with db() as con:
        orders = con.execute(
            "SELECT * FROM orders WHERE restaurant_slug=? ORDER BY id DESC",
            (slug,)
        ).fetchall()

    return render_template(
        "waiter.html",
        orders=orders,
        json_loads=json.loads,
        restaurant=restaurant,
        restaurant_slug=slug
    )


@app.route("/r/<slug>/kitchen")
def kitchen(slug):
    restaurant = restaurant_or_404(slug)
    if not restaurant:
        return "Restaurant not found", 404

    with db() as con:
        orders = con.execute("""
            SELECT * FROM orders
            WHERE restaurant_slug=? AND status NOT IN ('Served', 'Waiter Requested')
            ORDER BY id ASC
        """, (slug,)).fetchall()

    return render_template(
        "kitchen.html",
        orders=orders,
        json_loads=json.loads,
        restaurant=restaurant,
        restaurant_slug=slug
    )


@app.post("/r/<slug>/status/<int:order_id>")
def update_status(slug, order_id):
    if not restaurant_or_404(slug):
        return "Restaurant not found", 404

    status = request.form.get("status", "Received")
    if status not in STATUSES:
        status = "Received"

    with db() as con:
        con.execute("""
            UPDATE orders SET status=?
            WHERE id=? AND restaurant_slug=?
        """, (status, order_id, slug))

    return redirect(request.referrer or url_for("kitchen", slug=slug))


@app.post("/r/<slug>/call-waiter")
def call_waiter(slug):
    restaurant = restaurant_or_404(slug)
    if not restaurant:
        return jsonify({"ok": False, "message": "Restaurant not found"}), 404

    data = request.get_json(silent=True) or {}
    try:
        table_no = max(1, min(restaurant["tables"], int(data.get("table", 1))))
    except (TypeError, ValueError):
        table_no = 1

    with db() as con:
        con.execute("""
            INSERT INTO orders
            (restaurant_slug, table_no, customer_name, items, total,
             status, waiter_called, created_at)
            VALUES (?, ?, '', '[]', 0, 'Waiter Requested', 1, ?)
        """, (
            slug,
            table_no,
            datetime.now().strftime("%d %b %Y, %I:%M %p")
        ))

    return jsonify({
        "ok": True,
        "message": f"Waiter notified for Table {table_no}."
    })


@app.route("/r/<slug>/admin")
def admin(slug):
    restaurant = restaurant_or_404(slug)
    if not restaurant:
        return "Restaurant not found", 404

    with db() as con:
        orders = con.execute("""
            SELECT * FROM orders
            WHERE restaurant_slug=?
            ORDER BY id DESC
        """, (slug,)).fetchall()

        total_sales = con.execute("""
            SELECT COALESCE(SUM(total), 0)
            FROM orders
            WHERE restaurant_slug=? AND status='Served'
        """, (slug,)).fetchone()[0]

        active_tables = con.execute("""
            SELECT COUNT(DISTINCT table_no)
            FROM orders
            WHERE restaurant_slug=? AND status NOT IN ('Served')
        """, (slug,)).fetchone()[0]

        total_orders = con.execute("""
            SELECT COUNT(*) FROM orders WHERE restaurant_slug=?
        """, (slug,)).fetchone()[0]

    return render_template(
        "admin.html",
        orders=orders,
        total_sales=total_sales,
        active_tables=active_tables,
        total_orders=total_orders,
        json_loads=json.loads,
        restaurant=restaurant,
        restaurant_slug=slug
    )


@app.route("/r/<slug>/wifi")
def wifi(slug):
    restaurant = restaurant_or_404(slug)
    if not restaurant:
        return "Restaurant not found", 404
    return jsonify({
        "restaurant": restaurant["name"],
        "wifi": restaurant["wifi"]
    })


@app.route("/r/<slug>/qr-gallery")
def qr_gallery(slug):
    restaurant = restaurant_or_404(slug)
    if not restaurant:
        return "Restaurant not found", 404
    table_numbers = range(1, restaurant["tables"] + 1)
    return render_template(
        "qr_gallery.html",
        restaurant=restaurant,
        restaurant_slug=slug,
        table_numbers=table_numbers,
    )


@app.route("/r/<slug>/qr/<int:table_no>.png")
def table_qr(slug, table_no):
    restaurant = restaurant_or_404(slug)
    if not restaurant:
        return "Restaurant not found", 404
    if table_no < 1 or table_no > restaurant["tables"]:
        return "Table not found", 404
    target_url = url_for("restaurant_home", slug=slug, table=table_no, _external=True)
    qr = qrcode.QRCode(version=None, error_correction=qrcode.constants.ERROR_CORRECT_M,
                       box_size=10, border=4)
    qr.add_data(target_url)
    qr.make(fit=True)
    image = qr.make_image(fill_color="#090b0f", back_color="white")
    output = BytesIO()
    image.save(output, format="PNG")
    output.seek(0)
    return send_file(output, mimetype="image/png", download_name=f"{slug}-table-{table_no}.png")


@app.route("/health")
def health():
    return jsonify({"ok": True, "restaurants": len(RESTAURANTS)})


if __name__ == "__main__":
    init_db()
    app.run(debug=True)
