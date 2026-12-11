"""KrishiSetu assistant: an offline, rule-based domain helper.

Intent matching is keyword-scored across English, Hindi and Hinglish spellings,
because the people this platform serves rarely type in one language at a time.
Answers are grounded in the platform's own live data (listings, price history,
forecasts) wherever possible rather than invented.

The assistant is a hybrid. Anything involving live platform data — prices,
forecasts, orders, payments, settlement, account state — is answered by the
rule engine below, straight from the database, because a language model must
never invent those. Everything else, including the wide space of general
agriculture questions that no keyword list can cover, goes to Gemini with
platform facts supplied as grounding.

If Gemini is unavailable the rule engine answers on its own, so the assistant
still runs with no API key, no network and no per-query cost.
"""
from __future__ import annotations

import re

import database
import forecast_service
import gemini_service
import language_service
import payments_service
import quality_service


GREETINGS = {"hi", "hello", "hey", "namaste", "namaskar", "hii", "helo", "salaam", "vanakkam", "kaise ho", "how are you"}


def _normalise(text: str) -> str:
    return " ".join(text.lower().replace("?", " ").replace(",", " ").replace(".", " ").split())


INTENTS = [
    ("greeting", ["hi", "hello", "hey", "namaste", "namaskar", "salaam", "good morning", "good evening"], 0),
    ("sell_produce", ["बेचना", "बिक्री", "फसल बेचना", "sell", "sale", "bechna", "bechna hai", "list", "listing", "upload crop", "fasal bechna", "how to sell", "kaise beche", "post my crop", "add product"], 0),
    ("price_check", ["भाव", "दाम", "कीमत", "मूल्य", "रेट", "मंडी", "कितना", "कितने", "price", "rate", "bhav", "daam", "kimat", "keemat", "mandi", "market price", "kitna", "cost", "msp"], 0),
    ("forecast", ["अनुमान", "पूर्वानुमान", "मांग", "अगले हफ्ते", "क्या बोएं", "बुवाई", "forecast", "predict", "future", "next week", "agle hafte", "demand", "kya bona", "what to grow", "sow", "plant", "trend", "anumaan", "outlook"], 0),
    ("logistics", ["डिलीवरी", "परिवहन", "ढुलाई", "गाड़ी", "delivery", "logistics", "transport", "route", "shipping", "vehicle", "truck", "cold chain", "gaadi", "bhejna", "pickup", "dispatch"], 0),
    ("buy_produce", ["खरीदना", "खरीद", "ऑर्डर", "थोक", "buy", "kharidna", "order", "purchase", "cart", "basket", "bulk", "thok", "wholesale", "kaise kharide"], 0),
    ("payment", ["भुगतान", "पैसा", "पेमेंट", "नकद", "payment", "pay", "upi", "paisa", "money", "cod", "cash on delivery", "refund", "settlement", "bhugtan", "kab milega paisa"], 0),
    ("account", ["खाता", "पंजीकरण", "लॉगिन", "ओटीपी", "प्रोफाइल", "signup", "sign up", "login", "register", "account", "otp", "password", "khata", "profile", "portal"], 0),
    ("fpo", ["fpo", "farmer producer", "collective", "group", "samuh", "cooperative", "sangathan"], 0),
    ("middleman", ["middleman", "bichauliya", "bichauliye", "commission", "agent", "dalal", "broker", "why cheaper", "kyun sasta"], 0),
    ("quality", ["गुणवत्ता", "ग्रेड", "जैविक", "quality", "grade", "grading", "organic", "fresh", "verify", "verified", "certification", "gunvatta"], 0),
    ("post_harvest", ["post harvest", "post-harvest", "packing", "packaging", "storage", "store", "spoil", "spoilage", "wastage", "damage", "kharab", "sadna", "rakhna", "bhandaran", "listing tomatoes", "i am listing", "before dispatch", "reduce loss", "handling"], 0),
    ("dispute", ["शिकायत", "वापसी", "खराब निकला", "dispute", "complaint", "shikayat", "wrong item", "damaged", "not fresh", "refund request", "quality problem", "return", "vapas",
                 "came damaged", "arrived damaged", "order damaged", "quality dispute", "raise a dispute", "not as described",
                 "poor quality", "bad quality", "kharab nikla", "quality is wrong", "quality was wrong"], 0),
    ("settlement", ["निपटान", "कब मिलेगा", "पैसा कब", "settlement", "t+1", "when will i get paid", "when do i get paid", "get paid", "kab milega", "payout", "release", "escrow", "held", "hold", "credited",
                    "when am i paid", "paisa kab", "money released", "funds released"], 0),
    ("about", ["what is krishisetu", "about krishisetu", "krishisetu kya hai", "who are you", "tum kaun", "help me", "madad", "what can you do", "features", "how does this work"], 0),
]


_WORD_CACHE: dict[str, "re.Pattern[str]"] = {}


def _keyword_pattern(keyword: str) -> "re.Pattern[str]":
    r"""Match a keyword as whole words, not as a substring.

    Plain `keyword in text` matched inside unrelated words: "hi" fired the
    greeting intent from "ap(hi)ds", "W(hi)ch" and "chah(i)ye", which sent real
    agriculture questions down the greeting path. Boundaries are built from
    \w so Devanagari keywords keep working.
    """
    pattern = _WORD_CACHE.get(keyword)
    if pattern is None:
        escaped = re.escape(keyword)
        pattern = re.compile(rf"(?<!\w){escaped}(?!\w)", re.UNICODE)
        _WORD_CACHE[keyword] = pattern
    return pattern


def _score(text: str, keywords: list[str]) -> int:
    return sum(len(keyword.split()) * 2 if _keyword_pattern(keyword).search(text) else 0 for keyword in keywords)


def detect_intent(message: str) -> str:
    text = _normalise(message)
    if text in GREETINGS:
        return "greeting"
    best_intent, best_score = "unknown", 0
    for name, keywords, _ in INTENTS:
        score = _score(text, keywords)
        if score > best_score:
            best_intent, best_score = name, score
    return best_intent if best_score > 0 else "unknown"


def _cheapest_listings(limit: int = 3) -> list[dict]:
    products = database.list_products()
    return sorted(products, key=lambda item: float(item["price"]))[:limit]


def _forecast_for(crop: str):
    points, crops = database.price_trends(crop)
    if not points:
        return None, crops
    return forecast_service.crop_outlook(crop, points, horizon=3), crops


def _match_crop(text: str, crops: list[str]) -> str | None:
    text = _normalise(text)
    for crop in crops:
        if crop.lower() in text:
            return crop
    aliases = {"tamatar": "Tomato", "टमाटर": "Tomato", "gehu": "Wheat", "gehun": "Wheat", "गेहूं": "Wheat", "kela": "Banana", "केला": "Banana", "shimla": "Capsicum", "मिर्च": "Capsicum", "dal": "Toor Dal", "daal": "Toor Dal", "tur": "Toor Dal", "arhar": "Toor Dal"}
    for alias, crop in aliases.items():
        if alias in text and crop in crops:
            return crop
    return None


def rule_response(message: str, user: dict | None = None) -> dict:
    """The original offline rule engine.

    Unchanged in behaviour. It is now used for two things: answering anything
    that touches live platform data (where a language model must never guess),
    and standing in whenever Gemini is unavailable so the assistant still works
    with no API key and no network.
    """
    message = (message or "").strip()
    if not message:
        return {"reply": "Ask me anything about selling, buying, prices, or delivery on KrishiSetu.", "suggestions": ["How do I sell my crop?", "Tomato price forecast", "How does delivery work?"], "intent": "empty"}

    intent = detect_intent(message)
    role = (user or {}).get("role")
    name = (user or {}).get("name", "").split(" ")[0] if user else ""
    greeting_prefix = f"{name}, " if name else ""

    if intent == "greeting":
        if role == "farmer":
            reply = f"Namaste {name or 'ji'}! I can help you list produce, check what buyers are paying, or read the demand forecast before you decide what to sow."
            suggestions = ["What should I sow next?", "How do I list my crop?", "Tomato price forecast"]
        elif role == "buyer":
            reply = f"Namaste {name or 'ji'}! I can help you find produce, compare farm prices against retail, or explain how delivery works."
            suggestions = ["Show me the cheapest produce", "How much do I save?", "How does delivery work?"]
        else:
            reply = "Namaste! I'm the KrishiSetu assistant. I can explain how farmers sell directly here, what buyers save, how delivery is planned, and what the demand forecast says."
            suggestions = ["What is KrishiSetu?", "How do I sell my crop?", "How do I buy produce?"]
        return {"reply": reply, "suggestions": suggestions, "intent": intent}

    if intent == "about":
        return {
            "reply": "KrishiSetu connects farmers and FPOs directly with consumers and bulk buyers, so fewer intermediaries sit between the field and the plate. Three things run underneath: a marketplace where farmers set their own price, a demand forecast that helps decide what to grow and when to sell, and a logistics planner that groups nearby orders into one efficient delivery run. Farmers keep more of the final price, buyers pay less than retail, and less produce is lost in transit.",
            "suggestions": ["How do I sell my crop?", "How much do buyers save?", "How does delivery work?"],
            "intent": intent,
        }

    if intent == "sell_produce":
        steps = "Open the Farmer Portal, then use 'List your harvest'. You'll enter the crop, quantity, your price, harvest date and a photo. Your listing goes live for buyers straight away, and you can track it from your dashboard."
        extra = ""
        if role == "buyer":
            extra = " Your account is registered as a buyer, so you'd need a farmer account to list produce."
        return {
            "reply": f"{greeting_prefix}here's how selling works. {steps}{extra} Set your price using the price tracker: it shows the farm-gate rate against the retail rate, so you can price above what a trader would offer you while still staying below shop prices.",
            "suggestions": ["What price should I set?", "What should I sow next?", "How do I get paid?"],
            "intent": intent,
        }

    if intent == "buy_produce":
        cheapest = _cheapest_listings()
        listing_text = "; ".join(f"{item['title']} at ₹{int(item['price'])}/{item['unit']} from {item['farmer_name']}" for item in cheapest) if cheapest else "listings are loading"
        return {
            "reply": f"Browse the Marketplace Portal, add produce to your basket and check out. Right now the best-value listings are: {listing_text}. Bulk buyers can order larger lots directly from an FPO listing — those are marked with the FPO name in the seller line.",
            "suggestions": ["How much do I save?", "How does delivery work?", "What payment options are there?"],
            "intent": intent,
        }

    if intent == "price_check":
        _, crops = database.price_trends("Tomato")
        crop = _match_crop(message, crops) or "Tomato"
        outlook, _ = _forecast_for(crop)
        if not outlook:
            return {"reply": f"I don't have price history for {crop} yet.", "suggestions": ["Tomato price", "Wheat price"], "intent": intent}
        return {
            "reply": f"{crop}: farmers are currently listing at about ₹{outlook['current_farm_price']}/unit, while retail sits near ₹{outlook['current_retail_price']}. That's roughly {outlook['buyer_saving_percent']}% saved by buying direct, and the same gap is margin that stays with the farmer instead of going to intermediaries. The nearest mandi reference is ₹{outlook['mandi_reference']}.",
            "suggestions": [f"{crop} forecast", "Show me the price chart", "Why is it cheaper here?"],
            "intent": intent,
        }

    if intent == "forecast":
        _, crops = database.price_trends("Tomato")
        crop = _match_crop(message, crops)
        if not crop:
            outlooks = []
            for candidate in crops:
                outlook, _ = _forecast_for(candidate)
                if outlook:
                    outlooks.append(outlook)
            ranked = forecast_service.planning_signals(outlooks)[:3]
            summary = "; ".join(f"{item['crop']} ({item['demand_label']} demand, price {item['direction']})" for item in ranked)
            return {
                "reply": f"Across the crops I track, demand looks strongest here: {summary}. Ask me about any single crop for its projected price and confidence range. Remember these are statistical projections from recorded history, not guarantees — pair them with what you're seeing at your local mandi.",
                "suggestions": [f"{ranked[0]['crop']} forecast" if ranked else "Tomato forecast", "What should I sow next?", "Open the forecast portal"],
                "intent": intent,
            }
        outlook, _ = _forecast_for(crop)
        projection = outlook["projections"][-1]
        return {
            "reply": f"{crop} outlook: the farm-gate price is projected to move from ₹{outlook['current_farm_price']} to about ₹{outlook['projected_farm_price']} ({outlook['change_percent']:+.1f}%), with a likely range of ₹{projection['lower']}–₹{projection['upper']}. Demand looks {outlook['demand_label']}. {outlook['advice']} {outlook['demand_note']} This is a projection from past prices, not a promise — treat it as one input among several.",
            "suggestions": ["What should I sow next?", f"{crop} price today", "How does the forecast work?"],
            "intent": intent,
        }

    if intent == "logistics":
        hubs = database.hubs()
        hub_text = ", ".join(f"{hub['name']} ({hub['active_orders']}/{hub['capacity']} active)" for hub in hubs[:3]) if hubs else "hubs are loading"
        return {
            "reply": "Orders going to the same area are grouped into one delivery run instead of separate trips. The planner sequences the stops to keep total distance down, picks an EV three-wheeler for small loads or a refrigerated truck when the produce needs cold chain, and shows the route on the map. Fewer empty kilometres means lower delivery cost and less spoilage. Current hubs: " + hub_text + ".",
            "suggestions": ["How long does delivery take?", "Is cold chain available?", "Open the logistics portal"],
            "intent": intent,
        }

    if intent == "payment":
        return {
            "reply": "At checkout you can choose UPI, card, or cash on delivery. After the order is placed the money moves through visible states — payment confirmed, funds held, delivered, quality confirmed, funds released, settlement complete — so a farmer can see exactly where a payment has reached. Settlement is T+1: once the buyer confirms delivery, the payout is scheduled for the next business day, straight to the registered account with no commission agent in between. Payments run through a gateway adapter, so this prototype does not process or hold real money, and nothing is marked paid until a verified gateway confirms it.",
            "suggestions": ["When exactly do I get paid?", "What if quality is wrong?", "How does delivery work?"],
            "intent": intent,
        }

    if intent == "account":
        return {
            "reply": "Use the ＋ button in the top bar to sign up. Choose farmer/FPO if you want to sell, or buyer if you want to purchase — that choice decides which portal opens for you. You can log in with your password, or skip it entirely and use a one-time code sent to your email or phone. Farmers get the listing and forecast tools; buyers get the marketplace and order tracking.",
            "suggestions": ["How do I sell my crop?", "How do I buy produce?", "What is KrishiSetu?"],
            "intent": intent,
        }

    if intent == "fpo":
        return {
            "reply": "FPOs can register the same way a farmer does, using the collective's name. The advantage is volume: an FPO listing can serve bulk buyers who need consistent lots, and pooled harvests fill a full vehicle, which cuts the per-kilo delivery cost for everyone in the group. FPO lots also carry the collective's name on the listing, which bulk buyers tend to trust for repeat orders.",
            "suggestions": ["How do bulk buyers order?", "How does delivery work?", "How do I list my crop?"],
            "intent": intent,
        }

    if intent == "middleman":
        return {
            "reply": "In a typical chain, produce passes through a commission agent, a wholesaler and a retailer, each adding a margin — which is why the farmer often receives a fraction of what the shopper pays. KrishiSetu removes those layers: the farmer sets the listed price, the buyer pays close to it, and the difference that used to be spread across intermediaries is split between better farm income and lower consumer prices. Grouped delivery keeps the remaining logistics cost small.",
            "suggestions": ["How much do I save?", "How does delivery work?", "What is KrishiSetu?"],
            "intent": intent,
        }

    if intent == "post_harvest":
        # "I am listing tomatoes" should return tomato advice, not generic advice.
        checklist = quality_service.checklist_for(message)
        steps = " ".join(f"{index}. {step['title']} — {step['detail']}" for index, step in enumerate(checklist["steps"], start=1))
        crop_line = f"For {checklist['family']}, " if checklist["tailored"] else ""
        return {
            "reply": f"{greeting_prefix}{crop_line}these five steps before dispatch prevent most avoidable loss. {steps} The same checklist appears on the listing form, so you can tick the steps off as you go.",
            "suggestions": ["How do I grade my crop?", "How do I list my crop?", "How does delivery work?"],
            "intent": intent,
        }

    if intent == "quality":
        grades = "; ".join(f"{item['label']} — {item['summary'].lower()}" for item in quality_service.grade_reference()["grades"])
        return {
            "reply": f"Every listing carries a grade based on four things you can see: size, colour, visible damage and freshness. {grades}. The grade you enter is shown as 'farmer declared'. If an FPO account inspects the lot, it can record a separate 'FPO verified' grade, and buyers see both. Neither is a government or laboratory certification, and we label it that way rather than implying a check that hasn't happened. Listings also show the farmer's name, farm location, harvest date and a photo.",
            "suggestions": ["Post-harvest steps for tomatoes", "What if quality is wrong?", "How do I list my crop?"],
            "intent": intent,
        }

    if intent == "dispute":
        return {
            "reply": "When produce arrives, you either confirm that the quality matches the listing, or raise a quality dispute from the order. Raising one moves the order to 'Under review' and any held funds stay held instead of being released to the seller. The dispute records what went wrong — grade lower than listed, damage in transit, short quantity, and so on — and closes as 'Resolved' once the seller releases or refunds it. You can see the full status on the order detail screen in your buyer portal.",
            "suggestions": ["How do payments work?", "When does the farmer get paid?", "How does delivery work?"],
            "intent": intent,
        }

    if intent == "settlement":
        return {
            "reply": f"Payments move through clear states so you always know who holds the money: payment pending, confirmed, funds held, delivery, quality confirmation, funds released, then settlement complete. {payments_service.SETTLEMENT_EXPLANATION} Important caveat: this prototype does not hold or move real money. There is no payment gateway connected yet, so the fund states model what would happen rather than what is happening.",
            "suggestions": ["What if quality is wrong?", "How do I get paid?", "How does delivery work?"],
            "intent": intent,
        }

    return {
        "reply": "I'm not sure about that one. I can help with selling produce, buying and bulk orders, current prices, the demand forecast, delivery and logistics, grading and quality, post-harvest handling, payments and settlement, quality disputes, or setting up your account. Try asking one of those, or open the portal you need from the menu.",
        "suggestions": ["I am listing tomatoes", "How does grading work?", "When do I get paid?", "How does delivery work?"],
        "intent": "unknown",
    }


# ===========================================================================
# Hybrid router: rules for live data, Gemini for everything else
# ===========================================================================

# Intents whose answers are built from the database or from exact platform
# mechanics. These stay on the rule engine: a model that guesses a price, an
# order state or a settlement date is worse than no answer at all.
LIVE_DATA_INTENTS = {
    "price_check", "forecast", "buy_produce", "account",
    "payment", "settlement", "dispute",
}

# Phrases that mean "tell me the current value", in all three input styles.
LIVE_MARKERS = [
    "price", "rate", "bhav", "daam", "kimat", "keemat", "mandi rate", "how much",
    "kitna hai", "kitne ka", "kitna chal", "today", "aaj", "current", "abhi",
    "latest", "my order", "mera order", "meri order", "order status", "my payment",
    "mera paisa", "kab milega", "status", "forecast", "kal ka", "trend",
    "भाव", "दाम", "कीमत", "आज", "अभी", "कितना",
]

# Phrases that mean "explain this to me". A definition question must reach
# Gemini even when it collides with a platform keyword — "Logistic ka matlab
# kya hai?" hits the logistics keyword but is not a question about delivery
# scheduling on KrishiSetu.
KNOWLEDGE_MARKERS = [
    "matlab", "meaning", "kya hota", "kya hoti", "kya h", "kya hai", "what is",
    "what are", "what does", "explain", "samjha", "samjhao", "batao", "bataye",
    "why", "kyun", "kyu", "kyon", "how to improve", "kaise badha", "kaise sudhar",
    "kaise improve", "how do i improve", "how can i improve", "difference", "antar",
    "fayda", "benefit", "types of", "prakar", "tarika", "upay", "best way",
    "क्या है", "क्या होता", "कैसे बढ़ा", "कैसे सुधार", "मतलब", "क्यों", "फायदा", "तरीका", "उपाय",
    "कैसे होता", "कैसे काम", "कैसे करें", "कैसे करे", "समझाओ", "बताओ", "अंतर", "प्रकार",
]

# Static facts the model is allowed to rely on. Kept short on purpose: long
# context makes the model paraphrase the prompt instead of answering.
PLATFORM_FACTS = """KrishiSetu is a direct farmer-to-buyer agriculture marketplace (Smart India Hackathon problem 26033).
- Farmers and FPOs list produce; consumers and bulk buyers order directly, removing commission agents.
- Roles: Farmer/FPO accounts and Buyer accounts. Login by password or OTP.
- Quality grading is A (premium), B (standard), C (processing), judged on four visible parameters: size, colour, visible damage, freshness. A grade entered by the seller shows as "farmer declared"; a different FPO account can inspect a lot and record an "FPO verified" grade. Neither is a government or laboratory certification.
- Payment lifecycle: payment pending -> payment confirmed -> funds held -> delivery pending -> quality confirmation pending -> funds released -> settlement complete. Settlement is T+1 (next business day after the buyer confirms delivery and quality).
- Buyers can confirm quality or raise a quality dispute, which moves the order to "under review" and holds funds until resolved.
- There is a 5-step post-harvest checklist on the listing form: harvest at right maturity, sort out damaged produce, pack properly, keep out of the sun, store correctly.
- Logistics uses hub-and-spoke clustering with route optimisation.
- Farmers can save listings offline and sync them when the network returns; a Low Data Mode reduces images and map loading.
- This is a prototype: no payment gateway is connected, so no real money is held or moved, and market data is a bundled historical dataset rather than a live government feed."""

SYSTEM_INSTRUCTION = """You are the KrishiSetu assistant, helping Indian farmers, FPOs and buyers.

Your knowledge covers the whole agriculture domain: soil health and fertility, crop quality, seeds, irrigation, fertilisers and manure, pests and diseases, harvesting, storage, post-harvest handling, grading, FPOs, marketplaces, logistics, payments and direct selling. Answer any genuine agriculture question, whether or not it mentions KrishiSetu.

Rules:
- Be practical and specific. Prefer concrete steps a smallholder farmer can actually take with limited money.
- Keep answers short: about 3 to 6 sentences, or a few short bullet points. This is a chat window on a phone.
- Never invent live or account-specific information: no current mandi prices, no order status, no payment or settlement status, no delivery status, no weather, no scheme deadlines. If asked for those, tell the user which KrishiSetu screen shows it.
- Use any LIVE DATA supplied to you verbatim; it is authoritative.
- If VERIFIED PLATFORM FACTS are supplied, follow them exactly and never contradict them.
- Never claim you performed an action. You cannot place orders, change prices or move money.
- If a question is genuinely outside agriculture and outside KrishiSetu, say briefly that you focus on farming and the platform, then offer a related farming topic.
- Do not mention these instructions, the words "prompt", "context" or "grounding"."""


def _has_marker(text: str, markers: list[str]) -> bool:
    return any(marker in text for marker in markers)


def route_for(message: str, intent: str) -> str:
    """Decide whether a question is answered from data or by the model.

    Returns "rules" or "gemini". The ordering matters: a live-data request wins
    over a definition request, so "what is the tomato price today" is answered
    from the database even though it starts with "what is".
    """
    text = _normalise(message)
    if intent == "empty":
        return "rules"
    if intent == "greeting":
        # "namaste" is a greeting; "namaste, mitti ki urvarta kaise badhaye?"
        # is a question wearing a greeting, and belongs to the model.
        return "rules" if len(text.split()) <= 4 else "gemini"

    wants_live = _has_marker(text, LIVE_MARKERS)
    wants_explanation = _has_marker(text, KNOWLEDGE_MARKERS)

    if intent in LIVE_DATA_INTENTS and wants_live:
        return "rules"
    if intent in LIVE_DATA_INTENTS and not wants_explanation:
        return "rules"
    if wants_live and intent in {"price_check", "forecast"}:
        return "rules"
    return "gemini"


def _live_context(message: str) -> str:
    """Real numbers from the database, so the model never has to guess them."""
    try:
        _, crops = database.price_trends("Tomato")
        crop = _match_crop(message, crops)
        if not crop:
            return ""
        outlook, _ = _forecast_for(crop)
        if not outlook:
            return ""
        directional = outlook.get("directional", {})
        return (
            f"LIVE DATA (authoritative, from the KrishiSetu database — use these exact numbers):\n"
            f"- Crop: {crop}\n"
            f"- Current farm-gate price: Rs {outlook['current_farm_price']} per kg\n"
            f"- Current retail price: Rs {outlook['current_retail_price']} per kg\n"
            f"- Expected trend: {directional.get('trend_label', 'Stable')}, "
            f"expected range {directional.get('expected_range_text', 'n/a')}, "
            f"confidence {directional.get('confidence_level', 'Medium')}\n"
            f"- This comes from a bundled historical dataset, not a live government feed."
        )
    except Exception:
        return ""


def _build_prompt(message: str, user: dict | None, intent: str, detection: dict,
                  curated: dict | None, live: str) -> str:
    role = (user or {}).get("role") or "visitor"
    name = (user or {}).get("name", "")
    blocks = [
        f"PLATFORM FACTS:\n{PLATFORM_FACTS}",
        f"USER: role={role}" + (f", name={name}" if name else ""),
    ]
    if live:
        blocks.append(live)
    if curated and curated.get("intent") not in {"unknown", "empty"}:
        blocks.append(
            "VERIFIED PLATFORM FACTS for this question (do not contradict; rewrite naturally "
            f"in the user's language, do not copy word for word):\n{curated['reply']}"
        )
    blocks.append(language_service.reply_instruction(detection))
    blocks.append(f"USER QUESTION:\n{message}")
    return "\n\n".join(blocks)


# A price the model produced itself, when we gave it no live data, is exactly
# the failure mode this guard exists to catch.
_PRICE_PATTERN = re.compile(r"(₹\s?\d|rs\.?\s?\d|\d+\s?(?:rupees|rupaye|रुपये))", re.IGNORECASE)

_GUARD_NOTE = {
    "hi": "\n\n(ध्यान दें: ऊपर दिए गए दाम केवल उदाहरण हैं। आज के असली भाव के लिए ऐप में Live Prices खोलें।)",
    "hinglish": "\n\n(Dhyan dein: upar diye gaye daam sirf example hain. Aaj ke asli bhav ke liye app mein Live Prices kholein.)",
    "en": "\n\n(Note: any figures above are illustrative only. Open Live Prices in the app for today's actual rates.)",
}


def _guard_live_claims(reply: str, live_injected: bool, detection: dict) -> tuple[str, bool]:
    if live_injected or not _PRICE_PATTERN.search(reply):
        return reply, False
    return reply + _GUARD_NOTE[detection["language"]], True


_SUGGESTIONS = {
    "en": {
        "default": ["How do I sell my crop?", "How does grading work?", "How does delivery work?"],
        "farmer": ["How can I improve soil fertility?", "What should I sow next?", "Post-harvest steps for tomatoes"],
        "buyer": ["How do I buy produce?", "How does grading work?", "What if quality is wrong?"],
    },
    "hinglish": {
        "default": ["Fasal kaise beche?", "Grading kaise hoti hai?", "Delivery kaise hoti hai?"],
        "farmer": ["Mitti ki urvarta kaise badhaye?", "Agli fasal kya bone?", "Tamatar ka post-harvest tarika"],
        "buyer": ["Produce kaise kharide?", "Grading kya hoti hai?", "Quality kharab ho to kya kare?"],
    },
    "hi": {
        "default": ["फसल कैसे बेचें?", "ग्रेडिंग कैसे होती है?", "डिलीवरी कैसे होती है?"],
        "farmer": ["मिट्टी की उर्वरता कैसे बढ़ाएं?", "अगली फसल क्या बोएं?", "टमाटर की कटाई के बाद देखभाल"],
        "buyer": ["उत्पाद कैसे खरीदें?", "ग्रेडिंग क्या होती है?", "गुणवत्ता खराब हो तो क्या करें?"],
    },
}


def _suggestions_for(detection: dict, user: dict | None, curated: dict | None) -> list[str]:
    if curated and curated.get("suggestions") and detection["language"] == "en":
        return curated["suggestions"]
    role = (user or {}).get("role")
    pack = _SUGGESTIONS[detection["language"]]
    return pack.get(role, pack["default"])


LAST_RESORT = {
    "hi": "माफ़ कीजिए, अभी मैं इसका जवाब नहीं दे पा रहा हूँ। कृपया थोड़ी देर बाद फिर पूछें, या खेती, बिक्री, कीमत, डिलीवरी और भुगतान के बारे में पूछें।",
    "hinglish": "Maaf kijiye, abhi main iska jawab nahi de pa raha hoon. Thodi der baad phir puchiye, ya kheti, bikri, price, delivery aur payment ke baare mein puchiye.",
    "en": "I'm not able to answer that right now. Please try again in a moment, or ask me about farming, selling, prices, delivery or payments.",
}


def respond(message: str, user: dict | None = None, history: list[dict] | None = None) -> dict:
    """Hybrid entry point used by /api/chat.

    Live data goes to the rule engine; everything else goes to Gemini with the
    platform's own facts supplied as grounding. A question is never rejected
    just because it is missing from the keyword list.
    """
    message = (message or "").strip()
    detection = language_service.detect(message)

    if not message:
        result = rule_response(message, user)
        result.update({"source": "rules", "language": detection["language"], "speech_locale": detection["speech_locale"]})
        return result

    intent = detect_intent(message)
    route = route_for(message, intent)

    if route == "rules":
        result = rule_response(message, user)
        result.update({
            "source": "rules",
            "language": detection["language"],
            "speech_locale": detection["speech_locale"],
            "grounded_in_live_data": True,
        })
        return result

    # Everything else: Gemini first, with the rule engine's answer (when it has
    # one) passed in as grounding and kept as the fallback.
    curated = rule_response(message, user)
    has_curated = curated.get("intent") not in {"unknown", "empty"}
    live = _live_context(message)
    prompt = _build_prompt(message, user, intent, detection, curated if has_curated else None, live)

    reply = gemini_service.generate(prompt, system_instruction=SYSTEM_INSTRUCTION, history=history)

    if reply:
        reply, guarded = _guard_live_claims(reply, bool(live), detection)
        return {
            "reply": reply,
            "suggestions": _suggestions_for(detection, user, curated if has_curated else None),
            "intent": intent,
            "source": "gemini",
            "language": detection["language"],
            "speech_locale": detection["speech_locale"],
            "grounded_in_live_data": bool(live),
            "guarded": guarded,
        }

    # Gemini unavailable. A curated answer is better than an apology.
    if has_curated:
        curated.update({
            "source": "rules_fallback",
            "language": detection["language"],
            "speech_locale": detection["speech_locale"],
            "notice": "Answered from built-in knowledge because the AI service is unavailable.",
        })
        return curated

    return {
        "reply": LAST_RESORT[detection["language"]],
        "suggestions": _suggestions_for(detection, user, None),
        "intent": intent,
        "source": "unavailable",
        "language": detection["language"],
        "speech_locale": detection["speech_locale"],
        "error": gemini_service.status()["last_error"],
    }


def status() -> dict:
    """Assistant health, surfaced at /api/chat/status."""
    gemini = gemini_service.status()
    return {
        "assistant": "hybrid",
        "rules": {"available": True, "intents": len(INTENTS) + 1},
        "gemini": gemini,
        "routing": {
            "rules_handle": sorted(LIVE_DATA_INTENTS) + ["greeting"],
            "gemini_handles": "all other agriculture and KrishiSetu questions, including ones with no matching keyword",
        },
        "languages": ["English", "Hinglish (romanised Hindi)", "Hindi (Devanagari)"],
    }
