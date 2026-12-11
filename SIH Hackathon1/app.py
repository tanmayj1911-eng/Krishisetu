"""KrishiSetu zero-dependency marketplace server. Run: python app.py"""
from __future__ import annotations

import hashlib
import json
import math
import mimetypes
import os
import secrets
import urllib.error
from http import HTTPStatus
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from pathlib import Path
from urllib.parse import parse_qs, quote, urlparse
from urllib.request import Request, urlopen

import config

config.load_env()  # Must run before services read os.getenv at import time.

import chatbot_service
import database
import forecast_service
import otp_service
import payments_service
import quality_service
import upag_service


BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"
MAX_BODY_BYTES = 8 * 1024 * 1024


def resolve_actor(payload: dict, required_role: str | None = None) -> dict:
    """Resolve the acting user against the database.

    The prototype has no server-side sessions, so the client sends its user
    object. Rather than trust the role it claims, we look the account up by
    email/id and take the role from the stored record — a client cannot make
    itself a farmer by editing a JSON field. Replace this with a signed session
    or token check before production; the call sites do not need to change.
    """
    claimed = payload.get("user") or {}
    if not isinstance(claimed, dict):
        raise ValueError("Sign in again to continue.")
    email = str(claimed.get("email", "")).strip().lower()
    user = database.get_user_by_email(email) if email else None
    if not user:
        identifier = str(claimed.get("phone", "")).strip()
        user = database.get_user_by_identifier(identifier) if identifier else None
    if not user:
        raise ValueError("Please log in again before doing this.")
    if required_role and user["role"] != required_role:
        expected = "Farmer / FPO" if required_role == "farmer" else "Buyer"
        raise ValueError(f"This action needs a {expected} account.")
    return user


def owns_order_as_buyer(order: dict, user: dict) -> bool:
    if order.get("buyer_user_id") and int(order["buyer_user_id"]) == int(user["id"]):
        return True
    return str(order.get("customer_name", "")).strip().lower() == str(user["name"]).strip().lower()


def sells_in_order(order: dict, user: dict) -> bool:
    names = [name.strip().lower() for name in database.order_seller_names(order)]
    return str(user["name"]).strip().lower() in names


def decorate_product(product: dict | None) -> dict | None:
    """Attach the display-ready quality block without changing stored columns."""
    if not product:
        return product
    product["quality"] = quality_service.describe_quality(product)
    try:
        completed = json.loads(product.get("post_harvest_json") or "[]")
    except (TypeError, ValueError):
        completed = []
    product["post_harvest"] = quality_service.checklist_progress(product.get("title", ""), completed)
    return product


def decorate_order(order: dict | None) -> dict | None:
    """Attach payment-state, settlement and dispute context to an order row."""
    if not order:
        return order
    state = order.get("payment_state") or payments_service.initial_state(order.get("payment_method", "UPI"))
    order["payment_state"] = state
    order["payment_state_detail"] = payments_service.describe_state(state)
    order["settlement"] = payments_service.settlement_status_for(order)
    order["flow"] = payments_service.flow_for(order.get("payment_method", "UPI"))
    order["dispute_status_label"] = quality_service.DISPUTE_STATUSES.get(order.get("dispute_status") or "none", "No dispute")
    return order


def haversine_km(a: tuple[float, float], b: tuple[float, float]) -> float:
    latitude_1, longitude_1 = map(math.radians, a)
    latitude_2, longitude_2 = map(math.radians, b)
    value = math.sin((latitude_2 - latitude_1) / 2) ** 2 + math.cos(latitude_1) * math.cos(latitude_2) * math.sin((longitude_2 - longitude_1) / 2) ** 2
    return 6371 * 2 * math.asin(math.sqrt(value))


def nearest_route(stops: list[dict]) -> list[dict]:
    route = [stops[0]]
    remaining = stops[1:]
    while remaining:
        current = route[-1]
        closest = min(remaining, key=lambda place: haversine_km((current["lat"], current["lng"]), (place["lat"], place["lng"])))
        route.append(closest)
        remaining.remove(closest)
    return route


def optimise_route(stops: list[dict]) -> dict:
    """Sequence delivery stops with a nearest-neighbour heuristic. The actual
    road-snapped path and live distance/duration are rendered client-side by
    the Google Maps Directions Service; this keeps route *sequencing* (which
    stop order minimises travel) as KrishiSetu's own logic either way."""
    normalised = [{"name": str(item.get("name", "Stop")), "lat": float(item["lat"]), "lng": float(item["lng"])} for item in stops]
    if len(normalised) < 2:
        raise ValueError("Add a collection point and at least one delivery stop.")
    if len(normalised) > 10:
        raise ValueError("Optimise up to 10 stops at a time.")
    ordered_stops = nearest_route(normalised)
    distance = sum(haversine_km((first["lat"], first["lng"]), (second["lat"], second["lng"])) for first, second in zip(ordered_stops, ordered_stops[1:]))
    return {
        "provider": "KrishiSetu route sequencing",
        "mode": "local",
        "ordered_stops": ordered_stops,
        "distance_km": round(distance, 1),
        "duration_min": round(distance / 28 * 60),
        "note": "Straight-line estimate; the map renders the actual Google Maps driving route and distance.",
    }


def hash_password(password: str, salt_hex: str | None = None) -> tuple[str, str]:
    """PBKDF2-HMAC-SHA256 with a per-user random salt. Standard-library only,
    consistent with the rest of this zero-dependency prototype."""
    salt_hex = salt_hex or secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), bytes.fromhex(salt_hex), 120_000)
    return digest.hex(), salt_hex


def public_user(user: dict) -> dict:
    """Never send password_hash/password_salt to the client."""
    return {"id": user["id"], "name": user["name"], "email": user["email"], "phone": user.get("phone") or "", "role": user["role"], "farm_location": user.get("farm_location") or "", "is_fpo": bool(user.get("is_fpo"))}


def auth_signup(payload: dict) -> dict:
    name = str(payload.get("name", "")).strip()
    email = str(payload.get("email", "")).strip().lower()
    phone = str(payload.get("phone", "")).strip()
    password = str(payload.get("password", ""))
    role = str(payload.get("role", "")).strip().lower()
    farm_location = str(payload.get("farm_location", "")).strip()
    if not name or not email or not password or role not in {"farmer", "buyer"}:
        raise ValueError("Name, email, password, and a role (farmer or buyer) are all required.")
    if "@" not in email or "." not in email.rsplit("@", 1)[-1]:
        raise ValueError("Enter a valid email address.")
    if len(password) < 6:
        raise ValueError("Password should be at least 6 characters.")
    if database.get_user_by_email(email):
        raise ValueError("An account with this email already exists. Try logging in instead.")
    if phone:
        digits = "".join(char for char in phone if char.isdigit())
        if len(digits) < 10:
            raise ValueError("Enter a valid phone number, or leave it blank.")
        if database.get_user_by_identifier(phone):
            raise ValueError("An account with this phone number already exists.")
    password_hash, password_salt = hash_password(password)
    # Only a farmer-side account can represent a producer collective.
    is_fpo = role == "farmer" and str(payload.get("is_fpo", "")).strip().lower() in {"1", "true", "on", "yes"}
    user = database.create_user(name, email, password_hash, password_salt, role, phone, farm_location, is_fpo)
    return public_user(user)


def auth_login(payload: dict) -> dict:
    email = str(payload.get("email", "")).strip().lower()
    password = str(payload.get("password", ""))
    if not email or not password:
        raise ValueError("Email and password are required.")
    user = database.get_user_by_email(email)
    if not user:
        raise ValueError("No account found with this email.")
    computed_hash, _ = hash_password(password, user["password_salt"])
    if not secrets.compare_digest(computed_hash, user["password_hash"]):
        raise ValueError("Incorrect password.")
    return public_user(user)


def generate_otp_code() -> str:
    return f"{secrets.randbelow(1_000_000):06d}"


def auth_otp_request(payload: dict) -> dict:
    identifier = str(payload.get("identifier", "")).strip()
    channel = str(payload.get("channel", "")).strip().lower()
    if channel not in {"email", "phone"}:
        raise ValueError("Choose email or phone to receive the code.")
    if not identifier:
        raise ValueError("Enter your email or phone number first.")
    if channel == "email" and ("@" not in identifier or "." not in identifier.rsplit("@", 1)[-1]):
        raise ValueError("Enter a valid email address.")
    if channel == "phone" and len("".join(char for char in identifier if char.isdigit())) < 10:
        raise ValueError("Enter a valid phone number.")
    last_sent = database.last_otp_time(identifier)
    if last_sent:
        from datetime import datetime, timedelta, timezone

        elapsed = datetime.now(timezone.utc) - datetime.fromisoformat(last_sent).replace(tzinfo=timezone.utc)
        if elapsed < timedelta(seconds=30):
            raise ValueError("Please wait a few seconds before requesting another code.")
    code = generate_otp_code()
    database.save_otp(identifier, channel, code)
    result = otp_service.dispatch(channel, identifier, code)
    if result["mode"] == "live":
        response = {"mode": "live", "message": "A one-time login code was sent."}
    else:
        response = {"mode": "demo", "message": "No SMS/email gateway is configured yet, so here is your demo login code.", "demo_code": result["demo_code"]}
    return response


def auth_otp_verify(payload: dict) -> dict:
    identifier = str(payload.get("identifier", "")).strip()
    code = str(payload.get("code", "")).strip()
    if not identifier or not code:
        raise ValueError("Enter the code that was sent to you.")
    if not database.verify_and_consume_otp(identifier, code):
        raise ValueError("That code is incorrect or has expired. Request a new one.")
    user = database.get_user_by_identifier(identifier)
    if not user:
        raise ValueError("No account found with this email or phone. Please sign up first.")
    return public_user(user)


def quality_verify(payload: dict) -> dict:
    """An FPO account records an inspected grade on someone else's listing."""
    user = resolve_actor(payload, "farmer")
    if not user.get("is_fpo"):
        raise ValueError("Only an account registered as an FPO / producer collective can verify a lot.")
    product_id = payload.get("product_id")
    if not str(product_id or "").strip().isdigit():
        raise ValueError("Which listing are you verifying?")
    product = database.get_product(int(product_id))
    if not product:
        raise ValueError("That listing no longer exists.")
    if product["farmer_name"].strip().lower() == user["name"].strip().lower():
        raise ValueError("A lot has to be verified by a different FPO account than the one that listed it.")
    grade = quality_service.normalise_grade(payload.get("grade"))
    if not grade:
        raise ValueError("Choose the grade you observed: A, B or C.")
    notes = str(payload.get("notes", "") or "").strip()[:400]
    updated = database.verify_product_grade(int(product_id), user["name"], grade, notes)
    return {
        "product": decorate_product(updated),
        "message": f"Recorded as FPO verified {quality_service.GRADES[grade]['label']} by {user['name']}.",
    }


def post_harvest_update(payload: dict, product_id: int) -> dict:
    user = resolve_actor(payload, "farmer")
    updated = database.update_post_harvest(product_id, user["name"], payload.get("completed") or [])
    return {"product": decorate_product(updated), "message": "Post-harvest checklist saved."}


def order_payment_action(payload: dict, order_code: str) -> dict:
    """Advance one step of the simulated escrow flow, with ownership checks."""
    user = resolve_actor(payload)
    order = database.get_order(order_code)
    if not order:
        raise ValueError("That order was not found.")
    role = user["role"]
    if role == "buyer" and not owns_order_as_buyer(order, user):
        raise ValueError("You can only act on your own orders.")
    if role == "farmer" and not sells_in_order(order, user):
        raise ValueError("You can only act on orders that contain your listings.")

    action = str(payload.get("action", "")).strip()
    current = order.get("payment_state") or payments_service.initial_state(order["payment_method"])
    target = payments_service.apply_action(current, action, role, order.get("dispute_status") or "none")

    settlement_due, dispute_status, quality_confirmed, fulfilment, payment_status = None, None, None, None, None
    note = payments_service.TRANSITIONS[action][3]
    if action == "confirm_payment":
        payment_status = "payment_confirmed"
        database.record_payment_event(order["id"], order["order_code"], "payment_confirmed", role, user["name"],
                                      "Payment confirmed. In production this requires a verified gateway webhook.")
    elif action == "mark_dispatched":
        fulfilment = "dispatched"
    elif action == "mark_delivered":
        fulfilment = "delivered"
    elif action == "confirm_quality":
        quality_confirmed = True
        settlement_due = payments_service.settlement_schedule()["settlement_due"]
        note = f"Buyer confirmed quality. T+1 settlement scheduled for {settlement_due}."
    elif action == "resolve_release":
        dispute_status = "resolved"
        settlement_due = payments_service.settlement_schedule()["settlement_due"]
        database.resolve_dispute(order_code, user["name"], "Released to seller")
    elif action == "resolve_refund":
        dispute_status = "resolved"
        payment_status = "refunded"
        database.resolve_dispute(order_code, user["name"], "Refunded to buyer")
    elif action == "complete_settlement":
        payment_status = "settled"

    updated = database.set_order_state(order_code, target, settlement_due=settlement_due,
                                       dispute_status=dispute_status, quality_confirmed=quality_confirmed,
                                       fulfilment_status=fulfilment, payment_status=payment_status)
    database.record_payment_event(order["id"], order["order_code"], target, role, user["name"], note)
    return {
        "order": decorate_order(updated),
        "events": database.payment_events(order_code),
        "message": f"{payments_service.PAYMENT_STATES[target]['label']}. {note}",
    }


def order_raise_dispute(payload: dict, order_code: str) -> dict:
    user = resolve_actor(payload, "buyer")
    order = database.get_order(order_code)
    if not order:
        raise ValueError("That order was not found.")
    if not owns_order_as_buyer(order, user):
        raise ValueError("You can only raise a dispute on your own order.")
    details = quality_service.validate_dispute(payload)
    current = order.get("payment_state") or payments_service.initial_state(order["payment_method"])
    target = payments_service.apply_action(current, "raise_dispute", "buyer", order.get("dispute_status") or "none")
    dispute = database.create_dispute(order, user["name"], details["reason"], details["detail"])
    updated = database.set_order_state(order_code, target, dispute_status="under_review")
    database.record_payment_event(order["id"], order["order_code"], target, "buyer", user["name"],
                                  f"Quality dispute raised: {details['reason']}. Funds stay held while it is reviewed.")
    return {
        "order": decorate_order(updated),
        "dispute": dispute,
        "events": database.payment_events(order_code),
        "message": "Dispute raised. The order is now under review and any held funds stay held.",
    }


def submit_rating(payload: dict) -> dict:
    user = resolve_actor(payload)
    rating = payments_service.validate_rating(payload)
    order_code = str(payload.get("order_code", "") or "").strip().upper()
    if order_code:
        order = database.get_order(order_code)
        if not order:
            raise ValueError("That order was not found.")
        if user["role"] == "buyer" and not owns_order_as_buyer(order, user):
            raise ValueError("You can only rate your own orders.")
        if user["role"] == "farmer" and not sells_in_order(order, user):
            raise ValueError("You can only rate orders that contain your listings.")
        if database.rating_exists(order_code, user["name"]):
            raise ValueError("You have already rated this order.")
    if rating["subject_name"].strip().lower() == user["name"].strip().lower():
        raise ValueError("You cannot rate your own account.")
    database.add_rating(rating, user["name"], user["role"], order_code)
    rows = database.list_ratings(rating["subject_type"], rating["subject_name"])
    return {"summary": payments_service.summarise_ratings(rows), "message": "Thanks — your rating has been recorded."}


def sync_offline_drafts(payload: dict) -> dict:
    """Publish listings a farmer created while offline.

    Each draft carries a client-generated id. If the same id has already been
    synced, the existing listing is returned instead of creating a duplicate,
    which is what makes a retry over a flaky connection safe.
    """
    user = resolve_actor(payload, "farmer")
    drafts = payload.get("drafts") or []
    if not isinstance(drafts, list):
        raise ValueError("Send the offline drafts as a list.")
    if len(drafts) > 25:
        raise ValueError("Sync up to 25 drafts at a time.")
    published, skipped, failed = [], [], []
    for draft in drafts:
        if not isinstance(draft, dict):
            continue
        draft_id = str(draft.get("draft_id", "") or "").strip()[:64]
        listing = draft.get("listing") or {}
        if not draft_id or not isinstance(listing, dict):
            failed.append({"draft_id": draft_id, "error": "This draft is missing its contents."})
            continue
        existing = database.draft_already_synced(draft_id, user["name"])
        if existing:
            skipped.append({"draft_id": draft_id, "product_id": existing})
            continue
        listing = {**listing, "farmer_name": user["name"]}
        try:
            product = database.add_product(listing)
            database.record_offline_draft(draft_id, user["name"], listing, product["id"])
            published.append({"draft_id": draft_id, "product": decorate_product(product)})
        except (ValueError, KeyError, TypeError) as error:
            failed.append({"draft_id": draft_id, "error": str(error)})
    return {
        "published": published,
        "already_synced": skipped,
        "failed": failed,
        "message": f"{len(published)} offline draft{'s' if len(published) != 1 else ''} published.",
    }


class KrishiSetuHandler(BaseHTTPRequestHandler):
    server_version = "KrishiSetu/1.0"

    def log_message(self, format, *args):
        print(f"[KrishiSetu] {self.address_string()} - {format % args}")

    def _json(self, data, status=HTTPStatus.OK):
        body = json.dumps(data, ensure_ascii=False, default=str).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _read_json(self):
        length = int(self.headers.get("Content-Length", 0))
        if length > MAX_BODY_BYTES:
            raise ValueError("Request is too large. Crop photos must be below 5 MB.")
        payload = self.rfile.read(length).decode("utf-8")
        return json.loads(payload or "{}")

    def _error(self, message, status=HTTPStatus.BAD_REQUEST):
        self._json({"error": message}, status)

    def do_GET(self):
        parsed = urlparse(self.path)
        query = {key: values[0] for key, values in parse_qs(parsed.query).items()}
        path = parsed.path
        try:
            if path == "/api/health":
                self._json({"status": "ok", "service": "KrishiSetu", "database": str(database.DB_PATH.name)})
            elif path == "/api/products":
                products = [decorate_product(item) for item in database.list_products(query.get("q", ""), query.get("category", ""))]
                self._json({"products": products})
            elif path == "/api/chat/status":
                self._json(chatbot_service.status())
            elif path == "/api/quality/reference":
                self._json(quality_service.grade_reference())
            elif path == "/api/quality/checklist":
                self._json(quality_service.checklist_for(query.get("crop", ""), query.get("category", "")))
            elif path == "/api/quality/pending":
                pending = [decorate_product(item) for item in database.products_awaiting_verification(query.get("farmer", ""))]
                self._json({"products": pending, "note": "An FPO account can inspect these lots and record a verified grade."})
            elif path == "/api/quality/disputes":
                self._json({"disputes": database.open_disputes_for_seller(query.get("seller", "")), "statuses": quality_service.DISPUTE_STATUSES, "reasons": quality_service.DISPUTE_REASONS})
            elif path == "/api/data-sources":
                self._json({**forecast_service.DATA_PROVENANCE, "upag": upag_service.status()})
            elif path == "/api/ratings":
                rows = database.list_ratings(query.get("subject_type", ""), query.get("subject_name", ""))
                self._json({"summary": payments_service.summarise_ratings(rows), "ratings": rows, "criteria": payments_service.RATING_CRITERIA})
            elif path == "/api/settlement/policy":
                self._json(payments_service.settlement_schedule())
            elif path.startswith("/api/orders/"):
                order = decorate_order(database.get_order(path.rsplit("/", 1)[1]))
                if not order:
                    self._json({"error": "Order not found"}, HTTPStatus.NOT_FOUND)
                else:
                    self._json({
                        "order": order,
                        "events": database.payment_events(order["order_code"]),
                        "dispute": database.get_dispute(order["order_code"]),
                        "states": payments_service.PAYMENT_STATES,
                    })
            elif path.startswith("/api/products/"):
                product = decorate_product(database.get_product(int(path.rsplit("/", 1)[1])))
                self._json({"product": product} if product else {"error": "Product not found"}, HTTPStatus.OK if product else HTTPStatus.NOT_FOUND)
            elif path == "/api/price-trends":
                crop = query.get("crop", "Tomato")
                points, crops = database.price_trends(crop)
                self._json({"crop": crop, "points": points, "crops": crops})
            elif path == "/api/upag/market-data":
                self._json(upag_service.market_data(query.get("crop", "Tomato")))
            elif path == "/api/upag/status":
                self._json(upag_service.status())
            elif path == "/api/logistics/hubs":
                self._json({"hubs": database.hubs()})
            elif path == "/api/config":
                # The Maps key is a browser-side key restricted by HTTP referrer
                # in Google Cloud Console; it is not a server secret.
                key = os.getenv("GOOGLE_MAPS_API_KEY", "").strip()
                self._json({"google_maps_key": key, "maps_configured": bool(key)})
            elif path == "/api/forecast":
                crop = query.get("crop", "Tomato")
                points, crops = database.price_trends(crop)
                self._json({**forecast_service.crop_outlook(crop, points), "crops": crops})
            elif path == "/api/forecast/signals":
                _, crops = database.price_trends("Tomato")
                outlooks = []
                for candidate in crops:
                    points, _ = database.price_trends(candidate)
                    if points:
                        outlooks.append(forecast_service.crop_outlook(candidate, points))
                self._json({"signals": forecast_service.planning_signals(outlooks)})
            elif path == "/api/dashboard":
                name = query.get("name", "").strip()
                role = query.get("role", "").strip().lower()
                if not name or role not in {"farmer", "buyer"}:
                    raise ValueError("Dashboard requires a valid user name and role.")
                data = database.dashboard_data(name, role)
                data["orders"] = [decorate_order(order) for order in data.get("orders", [])]
                data["sales"] = [decorate_order(order) for order in data.get("sales", [])]
                data["products"] = [decorate_product(product) for product in data.get("products", [])]
                data["ratings_summary"] = payments_service.summarise_ratings(data.get("ratings", []))
                data["settlement_policy"] = payments_service.settlement_schedule()
                self._json(data)
            else:
                self._serve_static(path)
        except (ValueError, KeyError) as error:
            self._error(str(error))
        except Exception as error:
            self._error(f"Unexpected server error: {error}", HTTPStatus.INTERNAL_SERVER_ERROR)

    def do_POST(self):
        parsed = urlparse(self.path)
        try:
            payload = self._read_json()
            if parsed.path == "/api/auth/signup":
                self._json({"user": auth_signup(payload)}, HTTPStatus.CREATED)
            elif parsed.path == "/api/auth/login":
                self._json({"user": auth_login(payload)}, HTTPStatus.OK)
            elif parsed.path == "/api/auth/otp/request":
                self._json(auth_otp_request(payload))
            elif parsed.path == "/api/auth/otp/verify":
                self._json({"user": auth_otp_verify(payload)})
            elif parsed.path == "/api/chat":
                self._json(chatbot_service.respond(
                    payload.get("message", ""),
                    payload.get("user"),
                    payload.get("history"),
                ))
            elif parsed.path == "/api/products":
                self._json({"product": decorate_product(database.add_product(payload)), "message": "Your crop listing is live for review."}, HTTPStatus.CREATED)
            elif parsed.path == "/api/quality/verify":
                self._json(quality_verify(payload))
            elif parsed.path == "/api/listings/sync":
                self._json(sync_offline_drafts(payload))
            elif parsed.path == "/api/ratings":
                self._json(submit_rating(payload), HTTPStatus.CREATED)
            elif parsed.path.startswith("/api/products/") and parsed.path.endswith("/post-harvest"):
                self._json(post_harvest_update(payload, int(parsed.path.split("/")[3])))
            elif parsed.path.startswith("/api/orders/") and parsed.path.endswith("/payment"):
                self._json(order_payment_action(payload, parsed.path.split("/")[3]))
            elif parsed.path.startswith("/api/orders/") and parsed.path.endswith("/dispute"):
                self._json(order_raise_dispute(payload, parsed.path.split("/")[3]), HTTPStatus.CREATED)
            elif parsed.path == "/api/orders":
                order = decorate_order(database.create_order(payload))
                # A gateway adapter belongs here. Never mark a payment settled
                # until its signed webhook has been verified server-side. The
                # states below model where funds would sit; they do not move money.
                self._json({
                    "order": order,
                    "payment": {
                        "provider": "Gateway adapter pending",
                        "status": order["payment_status"],
                        "state": order["payment_state"],
                        "simulated_escrow": True,
                        "settlement": payments_service.settlement_schedule(),
                        "message": "Select a live gateway (e.g. Razorpay) and add its secure server credentials to activate collection. Fund states shown here are a prototype model, not a real escrow account.",
                    },
                }, HTTPStatus.CREATED)
            elif parsed.path == "/api/routes/optimise":
                self._json(optimise_route(payload.get("stops", [])))
            elif parsed.path == "/api/fulfilment/plan":
                stops = payload.get("stops", [])
                route = optimise_route(stops)
                units = int(payload.get("units", 0))
                route["fulfilment"] = {
                    "strategy": "micro-cluster consolidation",
                    "suggested_vehicle": "EV cargo three-wheeler" if units <= 180 else "refrigerated mini-truck",
                    "orders_consolidated": max(1, round(units / 5)),
                    "estimated_empty_km_saved": round(route["distance_km"] * 0.28, 1),
                    "cold_chain_required": bool(payload.get("cold_chain", True)),
                }
                self._json(route)
            else:
                self._error("API route not found", HTTPStatus.NOT_FOUND)
        except json.JSONDecodeError:
            self._error("Send a valid JSON request body.")
        except ValueError as error:
            self._error(str(error))
        except Exception as error:
            self._error(f"Unexpected server error: {error}", HTTPStatus.INTERNAL_SERVER_ERROR)

    def _serve_static(self, request_path: str):
        requested = "index.html" if request_path in {"/", ""} else request_path.lstrip("/")
        candidate = (STATIC_DIR / requested).resolve()
        try:
            candidate.relative_to(STATIC_DIR.resolve())
        except ValueError:
            self.send_error(HTTPStatus.NOT_FOUND)
            return
        if not candidate.exists() or not candidate.is_file():
            self.send_error(HTTPStatus.NOT_FOUND)
            return
        body = candidate.read_bytes()
        mime_type = mimetypes.guess_type(str(candidate))[0] or "application/octet-stream"
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", f"{mime_type}; charset=utf-8" if mime_type.startswith("text/") or mime_type in {"application/javascript", "application/json"} else mime_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    database.initialise()
    port = int(os.getenv("PORT", "8000"))
    server = ThreadingHTTPServer(("127.0.0.1", port), KrishiSetuHandler)
    print(f"KrishiSetu is ready at http://127.0.0.1:{port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nKrishiSetu stopped.")
    finally:
        server.server_close()
