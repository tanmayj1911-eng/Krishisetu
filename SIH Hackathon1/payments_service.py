"""Payment lifecycle, settlement scheduling and trust ratings for KrishiSetu.

What this is
------------
A state machine that models where an order's money *would* sit at each point
in an escrow-style flow, so a buyer and a farmer can both see who currently
holds the funds and what has to happen next.

What this is not
----------------
It is not escrow. No money moves, nothing is held, and no gateway is
connected. Every state carries `simulated: True` and the API labels the whole
flow as a prototype. The point of modelling it properly is that when a real
gateway is added, the transitions below are the ones its webhooks drive —
`payment_confirmed` becomes "signed webhook verified" rather than "buyer
pressed a button", and nothing else in the flow has to change.

Standard library only.
"""
from __future__ import annotations

from datetime import date, datetime, timedelta, timezone


# --------------------------------------------------------------------------
# States
# --------------------------------------------------------------------------

PAYMENT_STATES = {
    "payment_pending": {
        "label": "Payment pending",
        "holder": "buyer",
        "detail": "The buyer has placed the order but payment has not been completed.",
    },
    "payment_confirmed": {
        "label": "Payment confirmed",
        "holder": "platform",
        "detail": "Payment has been confirmed. In production this state is only reached after a signed gateway webhook is verified on the server.",
    },
    "funds_held": {
        "label": "Funds held",
        "holder": "platform",
        "detail": "Funds are marked as held against this order until delivery and quality are confirmed.",
    },
    "delivery_pending": {
        "label": "Delivery pending",
        "holder": "platform",
        "detail": "The lot has been dispatched. Funds stay held until it arrives.",
    },
    "quality_confirmation_pending": {
        "label": "Quality confirmation pending",
        "holder": "platform",
        "detail": "Delivered. The buyer now confirms the produce matches the listing, or raises a quality dispute.",
    },
    "funds_released": {
        "label": "Funds released",
        "holder": "farmer",
        "detail": "The buyer confirmed the delivery. Funds are released to the seller and settlement is scheduled.",
    },
    "settlement_complete": {
        "label": "Settlement complete",
        "holder": "farmer",
        "detail": "Settlement has been paid out to the seller's registered account.",
    },
    "pay_on_delivery": {
        "label": "Pay on delivery",
        "holder": "buyer",
        "detail": "Cash on delivery: the buyer pays the driver, so no funds are held by the platform.",
    },
    "dispute": {
        "label": "Dispute",
        "holder": "platform",
        "detail": "A quality dispute is open. Funds stay held until it is resolved.",
    },
    "refunded": {
        "label": "Refunded",
        "holder": "buyer",
        "detail": "The dispute was resolved in the buyer's favour and the held amount is returned.",
    },
}

# The ordered happy path, used to draw the timeline in the UI.
PREPAID_FLOW = [
    "payment_pending",
    "payment_confirmed",
    "funds_held",
    "delivery_pending",
    "quality_confirmation_pending",
    "funds_released",
    "settlement_complete",
]

COD_FLOW = [
    "pay_on_delivery",
    "delivery_pending",
    "quality_confirmation_pending",
    "funds_released",
    "settlement_complete",
]

# action -> (allowed_from, resulting_state, who_may_do_it, human description)
TRANSITIONS = {
    "confirm_payment": (
        {"payment_pending"}, "funds_held", "buyer",
        "Buyer completes payment; the amount is marked held against the order.",
    ),
    "mark_dispatched": (
        {"funds_held", "pay_on_delivery"}, "delivery_pending", "farmer",
        "Seller dispatches the lot into the delivery cluster.",
    ),
    "mark_delivered": (
        {"delivery_pending"}, "quality_confirmation_pending", "farmer",
        "Delivery completed; the buyer is asked to check quality.",
    ),
    "confirm_quality": (
        {"quality_confirmation_pending"}, "funds_released", "buyer",
        "Buyer confirms the produce matches the listing; funds are released.",
    ),
    "raise_dispute": (
        {"quality_confirmation_pending", "delivery_pending"}, "dispute", "buyer",
        "Buyer reports a quality problem; funds stay held while it is reviewed.",
    ),
    "resolve_release": (
        {"dispute"}, "funds_released", "farmer",
        "Dispute resolved in the seller's favour; funds are released.",
    ),
    "resolve_refund": (
        {"dispute"}, "refunded", "farmer",
        "Dispute resolved in the buyer's favour; the held amount is returned.",
    ),
    "complete_settlement": (
        {"funds_released"}, "settlement_complete", "farmer",
        "Scheduled settlement paid out to the seller.",
    ),
}


def initial_state(payment_method: str) -> str:
    return "pay_on_delivery" if str(payment_method).upper() == "COD" else "payment_pending"


def flow_for(payment_method: str) -> list[str]:
    return COD_FLOW if str(payment_method).upper() == "COD" else PREPAID_FLOW


def describe_state(state: str) -> dict:
    meta = PAYMENT_STATES.get(state) or PAYMENT_STATES["payment_pending"]
    return {"state": state, "simulated": True, **meta}


def available_actions(state: str, role: str, dispute_status: str = "none") -> list[dict]:
    """Which buttons this user should actually see on this order."""
    actions = []
    for action, (allowed_from, target, actor, description) in TRANSITIONS.items():
        if state not in allowed_from or actor != role:
            continue
        if action == "raise_dispute" and dispute_status not in {"none", ""}:
            continue
        actions.append({
            "action": action,
            "to": target,
            "label": ACTION_LABELS.get(action, action.replace("_", " ").title()),
            "description": description,
        })
    return actions


ACTION_LABELS = {
    "confirm_payment": "Confirm payment",
    "mark_dispatched": "Mark as dispatched",
    "mark_delivered": "Mark as delivered",
    "confirm_quality": "Quality matches listing",
    "raise_dispute": "Raise a quality dispute",
    "resolve_release": "Resolve — release to seller",
    "resolve_refund": "Resolve — refund buyer",
    "complete_settlement": "Mark settlement paid",
}


def apply_action(current_state: str, action: str, role: str, dispute_status: str = "none") -> str:
    """Validate and apply one transition. Raises ValueError with a plain reason."""
    if action not in TRANSITIONS:
        raise ValueError("That payment action is not recognised.")
    allowed_from, target, actor, _ = TRANSITIONS[action]
    if role != actor:
        who = "the buyer" if actor == "buyer" else "the seller"
        raise ValueError(f"Only {who} can do this step.")
    if current_state not in allowed_from:
        current_label = PAYMENT_STATES.get(current_state, {}).get("label", current_state)
        raise ValueError(f"This order is at '{current_label}', so that step is not available yet.")
    if action == "raise_dispute" and dispute_status not in {"none", ""}:
        raise ValueError("A dispute is already open on this order.")
    return target


# --------------------------------------------------------------------------
# Settlement — T+1
# --------------------------------------------------------------------------

SETTLEMENT_RULE = "T+1"
SETTLEMENT_EXPLANATION = (
    "Settlement runs on T+1: once the buyer confirms delivery and quality, the "
    "seller's payout is scheduled for the next business day. Weekends are not "
    "business days, so a Friday confirmation settles on Monday."
)


def next_business_day(from_date: date) -> date:
    candidate = from_date + timedelta(days=1)
    while candidate.weekday() >= 5:  # 5 = Saturday, 6 = Sunday
        candidate += timedelta(days=1)
    return candidate


def settlement_schedule(confirmed_on: date | None = None) -> dict:
    confirmed_on = confirmed_on or date.today()
    due = next_business_day(confirmed_on)
    return {
        "rule": SETTLEMENT_RULE,
        "confirmed_on": confirmed_on.isoformat(),
        "settlement_due": due.isoformat(),
        "explanation": SETTLEMENT_EXPLANATION,
        "simulated": True,
    }


def settlement_status_for(order: dict) -> dict:
    """Human-readable settlement line for an order row."""
    state = order.get("payment_state") or "payment_pending"
    due = order.get("settlement_due") or ""
    if state == "settlement_complete":
        return {"status": "complete", "label": "Settled", "detail": f"Paid out on {due}." if due else "Settlement paid out."}
    if state == "funds_released" and due:
        try:
            is_due = date.fromisoformat(due) <= date.today()
        except ValueError:
            is_due = False
        return {
            "status": "due" if is_due else "scheduled",
            "label": "Settlement due" if is_due else "Settlement scheduled",
            "detail": f"T+1 settlement {'was due' if is_due else 'scheduled'} for {due}.",
        }
    if state == "dispute":
        return {"status": "on_hold", "label": "On hold", "detail": "Settlement pauses while a quality dispute is open."}
    if state == "refunded":
        return {"status": "cancelled", "label": "Not payable", "detail": "The order was refunded to the buyer."}
    return {
        "status": "pending",
        "label": "Awaiting confirmation",
        "detail": "Settlement is scheduled T+1 once the buyer confirms delivery and quality.",
    }


# --------------------------------------------------------------------------
# Trust ratings
# --------------------------------------------------------------------------

RATING_CRITERIA = {
    "on_time_payment": "Paid on time",
    "order_completion": "Completed the order",
    "no_cancellation": "Did not cancel",
    "overall": "Overall transaction",
}

SUBJECT_TYPES = {"buyer", "fpo"}


def validate_rating(payload: dict) -> dict:
    subject_type = str(payload.get("subject_type", "") or "").strip().lower()
    if subject_type not in SUBJECT_TYPES:
        raise ValueError("Rate either a buyer or an FPO/farmer.")
    subject_name = str(payload.get("subject_name", "") or "").strip()
    if not subject_name:
        raise ValueError("The account being rated is required.")

    def score(key: str) -> int:
        raw = payload.get(key, 0)
        try:
            value = int(float(raw))
        except (TypeError, ValueError):
            raise ValueError(f"'{RATING_CRITERIA.get(key, key)}' must be a rating from 1 to 5.")
        if not 1 <= value <= 5:
            raise ValueError(f"'{RATING_CRITERIA.get(key, key)}' must be a rating from 1 to 5.")
        return value

    return {
        "subject_type": subject_type,
        "subject_name": subject_name,
        "on_time_payment": score("on_time_payment"),
        "order_completion": score("order_completion"),
        "no_cancellation": score("no_cancellation"),
        "overall": score("overall"),
        "comment": str(payload.get("comment", "") or "").strip()[:400],
    }


def summarise_ratings(rows: list[dict]) -> dict:
    """Average each criterion. Returns a clearly-empty shape when there are none."""
    if not rows:
        return {
            "count": 0,
            "overall": None,
            "criteria": {key: None for key in RATING_CRITERIA},
            "label": "No ratings yet",
            "note": "Trust score appears after the first completed order is rated.",
        }
    criteria = {}
    for key in RATING_CRITERIA:
        values = [float(row[key]) for row in rows if row.get(key) is not None]
        criteria[key] = round(sum(values) / len(values), 1) if values else None
    overall = criteria.get("overall")
    if overall is None:
        label = "No ratings yet"
    elif overall >= 4.5:
        label = "Excellent"
    elif overall >= 4.0:
        label = "Very good"
    elif overall >= 3.0:
        label = "Fair"
    else:
        label = "Needs improvement"
    return {
        "count": len(rows),
        "overall": overall,
        "criteria": criteria,
        "label": label,
        "note": f"Averaged over {len(rows)} rated order{'s' if len(rows) != 1 else ''}.",
    }


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()
