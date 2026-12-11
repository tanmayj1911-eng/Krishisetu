"""SQLite persistence for the KrishiSetu demo.

The schema is deliberately compact so it can be replaced by PostgreSQL without
changing the HTTP API later in the project.
"""
from __future__ import annotations

import json
import sqlite3
from datetime import date, timedelta
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "data" / "krishi_setu.db"


PRODUCTS = [
    ("Aarav Patel", "AP", "Nashik, Maharashtra", "Farm-fresh Tomatoes", "ताज़े टमाटर", "Vegetables", 42, "kg", 32, 48, "2026-08-28", "Naturally ripened, graded on the farm and packed after order confirmation.", "https://images.unsplash.com/photo-1546470427-227c8b6fcd84?auto=format&fit=crop&w=900&q=85", 1, 1, 260),
    ("Meera Devi", "MD", "Kolar, Karnataka", "Crisp Green Capsicum", "हरी शिमला मिर्च", "Vegetables", 18, "kg", 54, 74, "2026-08-29", "Pesticide-responsible capsicum from a women-led producer group.", "https://images.unsplash.com/photo-1563565375-f3fdfdbefa83?auto=format&fit=crop&w=900&q=85", 1, 0, 95),
    ("Sanjay FPO", "SF", "Sehore, Madhya Pradesh", "Sharbati Wheat", "शरबती गेहूं", "Grains", 60, "kg", 36, 49, "2026-08-21", "Stone-mill friendly premium wheat, cleaned and traceable to the FPO lot.", "https://images.unsplash.com/photo-1574323347407-f5e1ad6d020b?auto=format&fit=crop&w=900&q=85", 1, 1, 740),
    ("Ritu Sharma", "RS", "Pune, Maharashtra", "Purple Brinjal", "बैंगनी बैंगन", "Vegetables", 16, "kg", 38, 58, "2026-08-29", "Harvested this morning. Ideal for bharta and roasting.", "https://images.unsplash.com/photo-1594282486552-05ccc31a4b0b?auto=format&fit=crop&w=900&q=85", 1, 0, 86),
    ("Ramesh Gowda", "RG", "Chikkaballapur, Karnataka", "Sweet Bananas", "मीठे केले", "Fruits", 12, "dozen", 52, 73, "2026-08-27", "Naturally ripened, carefully cushioned for door-step delivery.", "https://images.unsplash.com/photo-1571771894821-ce9b6c11b08e?auto=format&fit=crop&w=900&q=85", 1, 1, 130),
    ("Sundar Organics", "SO", "Mysuru, Karnataka", "Desi Toor Dal", "देसी तूर दाल", "Pulses", 1, "kg", 140, 178, "2026-08-12", "Unpolished toor dal from a certified organic collective.", "https://images.unsplash.com/photo-1515543904379-3d757afe72e4?auto=format&fit=crop&w=900&q=85", 1, 1, 310),
]


def connection() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def _add_column(conn: sqlite3.Connection, table: str, column: str, definition: str) -> None:
    """Additive-only migration.

    SQLite has no `ADD COLUMN IF NOT EXISTS`, so the established pattern in this
    file is to attempt the ALTER and ignore the error when the column is already
    there (or the table does not exist yet on a fresh install). Nothing here
    drops or rewrites a column, so an existing krishi_setu.db keeps every row.
    """
    try:
        conn.execute(f"ALTER TABLE {table} ADD COLUMN {column} {definition}")
    except sqlite3.OperationalError:
        pass


def initialise() -> None:
    with connection() as conn:
        _add_column(conn, "users", "phone", "TEXT")
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                farmer_name TEXT NOT NULL,
                farmer_initials TEXT NOT NULL,
                farm_location TEXT NOT NULL,
                title TEXT NOT NULL,
                hindi_title TEXT,
                category TEXT NOT NULL,
                quantity REAL NOT NULL,
                unit TEXT NOT NULL,
                price REAL NOT NULL,
                market_price REAL NOT NULL,
                harvest_date TEXT NOT NULL,
                description TEXT NOT NULL,
                image_url TEXT,
                image_data TEXT,
                is_verified INTEGER NOT NULL DEFAULT 0,
                is_organic INTEGER NOT NULL DEFAULT 0,
                inventory REAL NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );
            CREATE TABLE IF NOT EXISTS price_points (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                crop TEXT NOT NULL,
                record_date TEXT NOT NULL,
                farm_price REAL NOT NULL,
                retail_price REAL NOT NULL,
                mandi_price REAL NOT NULL,
                source TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS logistics_hubs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                city TEXT NOT NULL,
                latitude REAL NOT NULL,
                longitude REAL NOT NULL,
                capacity INTEGER NOT NULL,
                active_orders INTEGER NOT NULL
            );
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                phone TEXT,
                password_hash TEXT NOT NULL,
                password_salt TEXT NOT NULL,
                role TEXT NOT NULL CHECK (role IN ('farmer', 'buyer')),
                farm_location TEXT,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );
            CREATE TABLE IF NOT EXISTS otp_codes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                identifier TEXT NOT NULL,
                channel TEXT NOT NULL,
                code TEXT NOT NULL,
                expires_at TEXT NOT NULL,
                consumed INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );
            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                order_code TEXT NOT NULL UNIQUE,
                customer_name TEXT NOT NULL,
                customer_phone TEXT,
                address TEXT NOT NULL,
                items_json TEXT NOT NULL,
                total REAL NOT NULL,
                payment_method TEXT NOT NULL,
                payment_status TEXT NOT NULL,
                fulfilment_status TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );
            CREATE TABLE IF NOT EXISTS payment_events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                order_id INTEGER NOT NULL,
                order_code TEXT NOT NULL,
                state TEXT NOT NULL,
                actor_role TEXT NOT NULL,
                actor_name TEXT NOT NULL,
                note TEXT NOT NULL DEFAULT '',
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );
            CREATE TABLE IF NOT EXISTS quality_disputes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                order_id INTEGER NOT NULL,
                order_code TEXT NOT NULL,
                raised_by TEXT NOT NULL,
                reason TEXT NOT NULL,
                detail TEXT NOT NULL DEFAULT '',
                status TEXT NOT NULL DEFAULT 'raised',
                resolution TEXT NOT NULL DEFAULT '',
                resolved_by TEXT NOT NULL DEFAULT '',
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );
            CREATE TABLE IF NOT EXISTS trust_ratings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                subject_type TEXT NOT NULL,
                subject_name TEXT NOT NULL,
                order_code TEXT NOT NULL DEFAULT '',
                rater_name TEXT NOT NULL,
                rater_role TEXT NOT NULL,
                on_time_payment INTEGER NOT NULL,
                order_completion INTEGER NOT NULL,
                no_cancellation INTEGER NOT NULL,
                overall INTEGER NOT NULL,
                comment TEXT NOT NULL DEFAULT '',
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );
            CREATE TABLE IF NOT EXISTS offline_drafts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                client_draft_id TEXT NOT NULL,
                owner_name TEXT NOT NULL,
                payload_json TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'synced',
                product_id INTEGER,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                synced_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                UNIQUE (client_draft_id, owner_name)
            );
            """
        )

        # Additive columns for the quality, payment and trust features. Existing
        # products and orders keep working: every new column has a default that
        # matches how a pre-upgrade row already behaves.
        _add_column(conn, "users", "is_fpo", "INTEGER NOT NULL DEFAULT 0")
        for column, definition in (
            ("grade", "TEXT NOT NULL DEFAULT ''"),
            ("grade_source", "TEXT NOT NULL DEFAULT ''"),
            ("quality_size", "TEXT NOT NULL DEFAULT ''"),
            ("quality_colour", "TEXT NOT NULL DEFAULT ''"),
            ("quality_damage", "TEXT NOT NULL DEFAULT ''"),
            ("quality_freshness", "TEXT NOT NULL DEFAULT ''"),
            ("quality_notes", "TEXT NOT NULL DEFAULT ''"),
            ("fpo_verified", "INTEGER NOT NULL DEFAULT 0"),
            ("verified_by", "TEXT NOT NULL DEFAULT ''"),
            ("verified_at", "TEXT NOT NULL DEFAULT ''"),
            ("verified_grade", "TEXT NOT NULL DEFAULT ''"),
            ("post_harvest_json", "TEXT NOT NULL DEFAULT '[]'"),
        ):
            _add_column(conn, "products", column, definition)
        for column, definition in (
            ("payment_state", "TEXT NOT NULL DEFAULT ''"),
            ("dispute_status", "TEXT NOT NULL DEFAULT 'none'"),
            ("settlement_due", "TEXT NOT NULL DEFAULT ''"),
            ("quality_confirmed", "INTEGER NOT NULL DEFAULT 0"),
            ("buyer_user_id", "INTEGER"),
            ("updated_at", "TEXT NOT NULL DEFAULT ''"),
        ):
            _add_column(conn, "orders", column, definition)

        # Orders created before this upgrade have no payment_state. Derive one
        # from the payment_status they already carry so their timeline renders.
        conn.execute(
            "UPDATE orders SET payment_state = CASE WHEN payment_method = 'COD' "
            "THEN 'pay_on_delivery' ELSE 'payment_pending' END WHERE payment_state = ''"
        )
        if conn.execute("SELECT COUNT(*) FROM products").fetchone()[0] == 0:
            conn.executemany(
                """
                INSERT INTO products (
                    farmer_name, farmer_initials, farm_location, title, hindi_title,
                    category, quantity, unit, price, market_price, harvest_date,
                    description, image_url, is_verified, is_organic, inventory
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                PRODUCTS,
            )
        if conn.execute("SELECT COUNT(*) FROM price_points").fetchone()[0] == 0:
            _seed_price_points(conn)
        if conn.execute("SELECT COUNT(*) FROM logistics_hubs").fetchone()[0] == 0:
            conn.executemany(
                "INSERT INTO logistics_hubs (name, city, latitude, longitude, capacity, active_orders) VALUES (?, ?, ?, ?, ?, ?)",
                [
                    ("Nashik Harvest Hub", "Nashik", 19.9975, 73.7898, 240, 138),
                    ("Pune Fresh Centre", "Pune", 18.5204, 73.8567, 330, 204),
                    ("Bengaluru South Hub", "Bengaluru", 12.9716, 77.5946, 420, 278),
                ],
            )


def _seed_price_points(conn: sqlite3.Connection) -> None:
    # Demonstration historical points; the live provider replaces them when an
    # UPAg Open API feed is configured.
    baseline = {
        "Tomato": (32, 48, [36, 34, 30, 31, 35, 32, 32]),
        "Capsicum": (54, 74, [65, 61, 59, 58, 56, 55, 54]),
        "Wheat": (36, 49, [35, 36, 37, 36, 35, 36, 36]),
        "Banana": (52, 73, [47, 48, 51, 53, 50, 52, 52]),
        "Toor Dal": (140, 178, [150, 147, 143, 142, 141, 139, 140]),
    }
    today = date.today()
    rows = []
    for crop, (farm, retail, values) in baseline.items():
        for index, mandi in enumerate(values):
            adjustment = mandi - values[-1]
            rows.append((crop, (today - timedelta(days=(6 - index) * 5)).isoformat(), max(1, farm + adjustment * 0.55), max(1, retail + adjustment * 0.9), mandi, "UPAg-compatible market feed"))
    conn.executemany(
        "INSERT INTO price_points (crop, record_date, farm_price, retail_price, mandi_price, source) VALUES (?, ?, ?, ?, ?, ?)",
        rows,
    )


def rows_as_dicts(rows):
    return [dict(row) for row in rows]


def list_products(query: str = "", category: str = ""):
    statement = "SELECT * FROM products WHERE inventory > 0"
    params = []
    if query:
        statement += " AND (title LIKE ? OR farmer_name LIKE ? OR farm_location LIKE ? OR category LIKE ?)"
        needle = f"%{query}%"
        params.extend([needle, needle, needle, needle])
    if category and category != "All":
        statement += " AND category = ?"
        params.append(category)
    statement += " ORDER BY is_verified DESC, created_at DESC"
    with connection() as conn:
        return rows_as_dicts(conn.execute(statement, params).fetchall())


def get_product(product_id: int):
    with connection() as conn:
        row = conn.execute("SELECT * FROM products WHERE id = ?", (product_id,)).fetchone()
    return dict(row) if row else None


def add_product(payload: dict) -> dict:
    import quality_service

    required = ["farmer_name", "farm_location", "title", "category", "quantity", "unit", "price", "market_price", "harvest_date", "description"]
    missing = [key for key in required if not str(payload.get(key, "")).strip()]
    if missing:
        raise ValueError(f"Missing required listing fields: {', '.join(missing)}")
    initials = "".join(word[:1] for word in payload["farmer_name"].split()[:2]).upper() or "FP"
    # Quality is optional: a listing with no grade stays exactly as valid as it
    # was before this feature existed, and simply shows as "Not graded".
    quality = quality_service.normalise_quality(payload)
    checklist = json.dumps([str(step) for step in (payload.get("post_harvest") or [])])
    values = (
        payload["farmer_name"].strip(), initials, payload["farm_location"].strip(), payload["title"].strip(),
        payload.get("hindi_title", "").strip(), payload["category"].strip(), float(payload["quantity"]),
        payload["unit"].strip(), float(payload["price"]), float(payload["market_price"]),
        payload["harvest_date"], payload["description"].strip(), payload.get("image_url", ""),
        payload.get("image_data", ""), int(bool(payload.get("is_organic"))), float(payload.get("inventory", payload["quantity"])),
        quality["grade"], quality["grade_source"], quality["quality_size"], quality["quality_colour"],
        quality["quality_damage"], quality["quality_freshness"], quality["quality_notes"], checklist,
    )
    with connection() as conn:
        cursor = conn.execute(
            """
            INSERT INTO products (farmer_name, farmer_initials, farm_location, title, hindi_title, category,
                quantity, unit, price, market_price, harvest_date, description, image_url, image_data,
                is_verified, is_organic, inventory,
                grade, grade_source, quality_size, quality_colour, quality_damage, quality_freshness,
                quality_notes, post_harvest_json)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 0, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            values,
        )
    return get_product(cursor.lastrowid)


def verify_product_grade(product_id: int, verifier_name: str, grade: str, notes: str = "") -> dict:
    """Record an FPO's inspected grade against a listing.

    The farmer's own declared grade is left untouched in `grade`, so the buyer
    can see both what was claimed and what was verified.
    """
    from datetime import datetime, timezone

    with connection() as conn:
        conn.execute(
            """UPDATE products SET fpo_verified = 1, verified_by = ?, verified_at = ?, verified_grade = ?,
                is_verified = 1, quality_notes = CASE WHEN ? = '' THEN quality_notes ELSE ? END
                WHERE id = ?""",
            (verifier_name, datetime.now(timezone.utc).isoformat(timespec="seconds"), grade, notes, notes, product_id),
        )
    return get_product(product_id)


def update_post_harvest(product_id: int, farmer_name: str, completed: list) -> dict:
    with connection() as conn:
        row = conn.execute("SELECT farmer_name FROM products WHERE id = ?", (product_id,)).fetchone()
        if not row:
            raise ValueError("That listing no longer exists.")
        if row["farmer_name"].strip().lower() != farmer_name.strip().lower():
            raise ValueError("You can only update the checklist on your own listing.")
        conn.execute(
            "UPDATE products SET post_harvest_json = ? WHERE id = ?",
            (json.dumps([str(step) for step in (completed or [])]), product_id),
        )
    return get_product(product_id)


def products_awaiting_verification(exclude_farmer: str = "", limit: int = 12) -> list[dict]:
    """Listings another FPO account could inspect and verify."""
    with connection() as conn:
        rows = conn.execute(
            """SELECT * FROM products WHERE fpo_verified = 0 AND inventory > 0
                AND LOWER(TRIM(farmer_name)) != LOWER(TRIM(?))
                ORDER BY created_at DESC LIMIT ?""",
            (exclude_farmer or "", limit),
        ).fetchall()
    return rows_as_dicts(rows)



def dashboard_data(name: str, role: str) -> dict:
    """Return lightweight role-specific dashboard data for the prototype."""
    name = name.strip()
    role = role.strip().lower()
    with connection() as conn:
        if role == "farmer":
            products = conn.execute(
                "SELECT * FROM products WHERE farmer_name = ? ORDER BY created_at DESC",
                (name,),
            ).fetchall()
            orders = conn.execute(
                "SELECT * FROM orders ORDER BY created_at DESC LIMIT 20"
            ).fetchall()
            product_rows = rows_as_dicts(products)
            order_rows = rows_as_dicts(orders)
            # `orders` is left exactly as it was for backward compatibility.
            # `sales` is the subset this seller actually owns, and is what the
            # settlement and dispute controls act on.
            my_ids = {int(row["id"]) for row in product_rows}
            sales = []
            for order in order_rows:
                try:
                    items = json.loads(order["items_json"] or "[]")
                except (TypeError, ValueError):
                    items = []
                if any(str(item.get("id", "")).strip().isdigit() and int(item["id"]) in my_ids for item in items):
                    sales.append(order)
            return {
                "role": "farmer",
                "products": product_rows,
                "orders": order_rows,
                "sales": sales,
                "disputes": open_disputes_for_seller(name),
                "ratings": list_ratings("fpo", name, limit=20),
                "stats": {
                    "listings": len(products),
                    "verified": sum(int(row["is_verified"]) for row in products),
                    "inventory_units": round(sum(float(row["inventory"]) for row in product_rows), 2),
                    "orders_visible": len(orders),
                    "graded": sum(1 for row in product_rows if (row.get("grade") or "")),
                    "fpo_verified": sum(1 for row in product_rows if row.get("fpo_verified")),
                    "sales": len(sales),
                    "awaiting_settlement": sum(1 for row in sales if row.get("payment_state") == "funds_released"),
                },
            }
        orders = conn.execute(
            "SELECT * FROM orders WHERE customer_name = ? ORDER BY created_at DESC",
            (name,),
        ).fetchall()
        total = sum(float(row["total"]) for row in orders)
        order_rows = rows_as_dicts(orders)
        return {
            "role": "buyer",
            "orders": order_rows,
            "ratings": list_ratings("buyer", name, limit=20),
            "stats": {
                "orders": len(orders),
                "total_spent": round(total, 2),
                "active_orders": sum(row["fulfilment_status"] != "delivered" for row in orders),
                "items": sum(len(json.loads(row["items_json"])) for row in orders),
                "awaiting_confirmation": sum(1 for row in order_rows if row.get("payment_state") == "quality_confirmation_pending"),
                "open_disputes": sum(1 for row in order_rows if row.get("dispute_status") in {"raised", "under_review"}),
            },
        }

def price_trends(crop: str):
    with connection() as conn:
        rows = conn.execute("SELECT crop, record_date, farm_price, retail_price, mandi_price, source FROM price_points WHERE crop = ? ORDER BY record_date", (crop,)).fetchall()
        crops = [row[0] for row in conn.execute("SELECT DISTINCT crop FROM price_points ORDER BY crop").fetchall()]
    return rows_as_dicts(rows), crops


def hubs():
    with connection() as conn:
        return rows_as_dicts(conn.execute("SELECT * FROM logistics_hubs ORDER BY active_orders DESC").fetchall())


def get_user_by_email(email: str):
    with connection() as conn:
        row = conn.execute("SELECT * FROM users WHERE email = ?", (email.strip().lower(),)).fetchone()
    return dict(row) if row else None


def get_user_by_identifier(identifier: str):
    """Look a user up by email OR phone, for OTP login where either can be used."""
    identifier = identifier.strip().lower()
    with connection() as conn:
        row = conn.execute("SELECT * FROM users WHERE email = ? OR phone = ?", (identifier, identifier)).fetchone()
    return dict(row) if row else None


def create_user(name: str, email: str, password_hash: str, password_salt: str, role: str, phone: str = "", farm_location: str = "", is_fpo: bool = False) -> dict:
    with connection() as conn:
        cursor = conn.execute(
            """INSERT INTO users (name, email, phone, password_hash, password_salt, role, farm_location, is_fpo)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (name.strip(), email.strip().lower(), (phone.strip().lower() or None), password_hash, password_salt, role, farm_location.strip(), int(bool(is_fpo))),
        )
        row = conn.execute("SELECT * FROM users WHERE id = ?", (cursor.lastrowid,)).fetchone()
    return dict(row)


def save_otp(identifier: str, channel: str, code: str, ttl_minutes: int = 5) -> None:
    from datetime import datetime, timedelta, timezone

    identifier = identifier.strip().lower()
    expires_at = (datetime.now(timezone.utc) + timedelta(minutes=ttl_minutes)).isoformat()
    with connection() as conn:
        conn.execute("DELETE FROM otp_codes WHERE identifier = ?", (identifier,))
        conn.execute(
            "INSERT INTO otp_codes (identifier, channel, code, expires_at) VALUES (?, ?, ?, ?)",
            (identifier, channel, code, expires_at),
        )


def last_otp_time(identifier: str):
    with connection() as conn:
        row = conn.execute(
            "SELECT created_at FROM otp_codes WHERE identifier = ? ORDER BY id DESC LIMIT 1",
            (identifier.strip().lower(),),
        ).fetchone()
    return row["created_at"] if row else None


def verify_and_consume_otp(identifier: str, code: str) -> bool:
    from datetime import datetime, timezone

    identifier = identifier.strip().lower()
    with connection() as conn:
        row = conn.execute(
            "SELECT * FROM otp_codes WHERE identifier = ? AND consumed = 0 ORDER BY id DESC LIMIT 1",
            (identifier,),
        ).fetchone()
        if not row or row["code"] != code:
            return False
        if datetime.fromisoformat(row["expires_at"]) < datetime.now(timezone.utc):
            return False
        conn.execute("UPDATE otp_codes SET consumed = 1 WHERE id = ?", (row["id"],))
        return True


def create_order(payload: dict) -> dict:
    import secrets

    items = payload.get("items") or []
    if not items or not payload.get("customer_name") or not payload.get("address"):
        raise ValueError("Customer name, delivery address, and at least one item are required.")
    import payments_service

    total = sum(float(item.get("price", 0)) * float(item.get("quantity", 0)) for item in items)
    code = f"KS-{date.today().strftime('%y%m%d')}-{secrets.token_hex(3).upper()}"
    payment_method = payload.get("payment_method", "UPI")
    status = "pay_on_delivery" if payment_method == "COD" else "payment_initiated"
    payment_state = payments_service.initial_state(payment_method)
    buyer_user_id = payload.get("buyer_user_id")
    with connection() as conn:
        cursor = conn.execute(
            """INSERT INTO orders (order_code, customer_name, customer_phone, address, items_json, total,
                payment_method, payment_status, fulfilment_status, payment_state, dispute_status,
                buyer_user_id, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'none', ?, ?)""",
            (code, payload["customer_name"], payload.get("customer_phone", ""), payload["address"], json.dumps(items), total,
             payment_method, status, "cluster_queued", payment_state,
             int(buyer_user_id) if str(buyer_user_id or "").strip().isdigit() else None,
             payments_service.now_iso()),
        )
        order_id = cursor.lastrowid
        conn.execute(
            """INSERT INTO payment_events (order_id, order_code, state, actor_role, actor_name, note)
                VALUES (?, ?, ?, 'buyer', ?, ?)""",
            (order_id, code, payment_state, payload["customer_name"],
             "Order placed. No real payment is processed in this prototype."),
        )
        row = conn.execute("SELECT * FROM orders WHERE id = ?", (order_id,)).fetchone()
    return dict(row)


# ---------------------------------------------------------------------------
# Order lifecycle
# ---------------------------------------------------------------------------

def get_order(order_code: str):
    with connection() as conn:
        row = conn.execute("SELECT * FROM orders WHERE order_code = ?", (order_code.strip().upper(),)).fetchone()
    return dict(row) if row else None


def order_seller_names(order: dict) -> list[str]:
    """Which farmer/FPO accounts sold the items in this order.

    Used for authorisation: only a seller whose listing is in the order may
    dispatch it, mark it delivered or resolve its dispute.
    """
    try:
        items = json.loads(order.get("items_json") or "[]")
    except (TypeError, ValueError):
        return []
    ids = [int(item["id"]) for item in items if str(item.get("id", "")).strip().isdigit()]
    if not ids:
        return []
    placeholders = ",".join("?" for _ in ids)
    with connection() as conn:
        rows = conn.execute(f"SELECT DISTINCT farmer_name FROM products WHERE id IN ({placeholders})", ids).fetchall()
    return [row["farmer_name"] for row in rows]


def record_payment_event(order_id: int, order_code: str, state: str, actor_role: str, actor_name: str, note: str = "") -> None:
    with connection() as conn:
        conn.execute(
            """INSERT INTO payment_events (order_id, order_code, state, actor_role, actor_name, note)
                VALUES (?, ?, ?, ?, ?, ?)""",
            (order_id, order_code, state, actor_role, actor_name, note),
        )


def payment_events(order_code: str) -> list[dict]:
    with connection() as conn:
        rows = conn.execute(
            "SELECT * FROM payment_events WHERE order_code = ? ORDER BY id",
            (order_code.strip().upper(),),
        ).fetchall()
    return rows_as_dicts(rows)


def set_order_state(order_code: str, payment_state: str, settlement_due: str | None = None,
                    dispute_status: str | None = None, quality_confirmed: bool | None = None,
                    fulfilment_status: str | None = None, payment_status: str | None = None) -> dict:
    import payments_service

    assignments = ["payment_state = ?", "updated_at = ?"]
    params: list = [payment_state, payments_service.now_iso()]
    for column, value in (
        ("settlement_due", settlement_due),
        ("dispute_status", dispute_status),
        ("fulfilment_status", fulfilment_status),
        ("payment_status", payment_status),
    ):
        if value is not None:
            assignments.append(f"{column} = ?")
            params.append(value)
    if quality_confirmed is not None:
        assignments.append("quality_confirmed = ?")
        params.append(int(bool(quality_confirmed)))
    params.append(order_code.strip().upper())
    with connection() as conn:
        conn.execute(f"UPDATE orders SET {', '.join(assignments)} WHERE order_code = ?", params)
    return get_order(order_code)


# ---------------------------------------------------------------------------
# Quality disputes
# ---------------------------------------------------------------------------

def create_dispute(order: dict, raised_by: str, reason: str, detail: str) -> dict:
    import payments_service

    with connection() as conn:
        open_row = conn.execute(
            "SELECT id FROM quality_disputes WHERE order_code = ? AND status != 'resolved'",
            (order["order_code"],),
        ).fetchone()
        if open_row:
            raise ValueError("A dispute is already open on this order.")
        cursor = conn.execute(
            """INSERT INTO quality_disputes (order_id, order_code, raised_by, reason, detail, status, updated_at)
                VALUES (?, ?, ?, ?, ?, 'under_review', ?)""",
            (order["id"], order["order_code"], raised_by, reason, detail, payments_service.now_iso()),
        )
        row = conn.execute("SELECT * FROM quality_disputes WHERE id = ?", (cursor.lastrowid,)).fetchone()
    return dict(row)


def resolve_dispute(order_code: str, resolved_by: str, resolution: str) -> dict | None:
    import payments_service

    with connection() as conn:
        conn.execute(
            """UPDATE quality_disputes SET status = 'resolved', resolution = ?, resolved_by = ?, updated_at = ?
                WHERE order_code = ? AND status != 'resolved'""",
            (resolution, resolved_by, payments_service.now_iso(), order_code.strip().upper()),
        )
        row = conn.execute(
            "SELECT * FROM quality_disputes WHERE order_code = ? ORDER BY id DESC LIMIT 1",
            (order_code.strip().upper(),),
        ).fetchone()
    return dict(row) if row else None


def get_dispute(order_code: str) -> dict | None:
    with connection() as conn:
        row = conn.execute(
            "SELECT * FROM quality_disputes WHERE order_code = ? ORDER BY id DESC LIMIT 1",
            (order_code.strip().upper(),),
        ).fetchone()
    return dict(row) if row else None


def open_disputes_for_seller(seller_name: str, limit: int = 10) -> list[dict]:
    """Disputes on orders that contain this seller's listings."""
    with connection() as conn:
        rows = conn.execute(
            "SELECT * FROM quality_disputes WHERE status != 'resolved' ORDER BY id DESC LIMIT 60"
        ).fetchall()
    disputes = []
    for row in rows_as_dicts(rows):
        order = get_order(row["order_code"])
        if not order:
            continue
        names = [name.strip().lower() for name in order_seller_names(order)]
        if seller_name.strip().lower() in names:
            row["order_total"] = order["total"]
            row["customer_name"] = order["customer_name"]
            disputes.append(row)
        if len(disputes) >= limit:
            break
    return disputes


# ---------------------------------------------------------------------------
# Trust ratings
# ---------------------------------------------------------------------------

def add_rating(rating: dict, rater_name: str, rater_role: str, order_code: str = "") -> dict:
    with connection() as conn:
        cursor = conn.execute(
            """INSERT INTO trust_ratings (subject_type, subject_name, order_code, rater_name, rater_role,
                on_time_payment, order_completion, no_cancellation, overall, comment)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (rating["subject_type"], rating["subject_name"], order_code, rater_name, rater_role,
             rating["on_time_payment"], rating["order_completion"], rating["no_cancellation"],
             rating["overall"], rating["comment"]),
        )
        row = conn.execute("SELECT * FROM trust_ratings WHERE id = ?", (cursor.lastrowid,)).fetchone()
    return dict(row)


def list_ratings(subject_type: str = "", subject_name: str = "", limit: int = 50) -> list[dict]:
    statement = "SELECT * FROM trust_ratings WHERE 1 = 1"
    params: list = []
    if subject_type:
        statement += " AND subject_type = ?"
        params.append(subject_type.strip().lower())
    if subject_name:
        statement += " AND LOWER(TRIM(subject_name)) = ?"
        params.append(subject_name.strip().lower())
    statement += " ORDER BY id DESC LIMIT ?"
    params.append(limit)
    with connection() as conn:
        return rows_as_dicts(conn.execute(statement, params).fetchall())


def rating_exists(order_code: str, rater_name: str) -> bool:
    with connection() as conn:
        row = conn.execute(
            "SELECT id FROM trust_ratings WHERE order_code = ? AND LOWER(TRIM(rater_name)) = ?",
            (order_code, rater_name.strip().lower()),
        ).fetchone()
    return bool(row)


# ---------------------------------------------------------------------------
# Offline drafts
# ---------------------------------------------------------------------------

def record_offline_draft(client_draft_id: str, owner_name: str, payload: dict, product_id: int | None, status: str = "synced") -> None:
    """Keep a server-side record of a draft that was written offline.

    The draft itself lives in the farmer's browser until connectivity returns;
    this table exists so a synced draft cannot be published twice if the same
    device retries, and so the sync history is auditable.
    """
    import payments_service

    with connection() as conn:
        conn.execute(
            """INSERT OR IGNORE INTO offline_drafts (client_draft_id, owner_name, payload_json, status, product_id, synced_at)
                VALUES (?, ?, ?, ?, ?, ?)""",
            (client_draft_id, owner_name, json.dumps(payload, default=str), status, product_id, payments_service.now_iso()),
        )


def draft_already_synced(client_draft_id: str, owner_name: str) -> int | None:
    with connection() as conn:
        row = conn.execute(
            "SELECT product_id FROM offline_drafts WHERE client_draft_id = ? AND owner_name = ?",
            (client_draft_id, owner_name),
        ).fetchone()
    return row["product_id"] if row else None
