"""Quality grading, FPO verification and post-harvest guidance for KrishiSetu.

Three deliberate honesty rules shape this module:

1. A grade entered by the person selling the lot is a *declaration*, never a
   certification. It is stored and displayed as "farmer declared".
2. A grade can be upgraded to "FPO verified" only when a *different* account,
   registered as a producer collective, inspects and records it. Nothing in
   this file claims a government or third-party laboratory certification,
   because no such check happens in this prototype.
3. Post-harvest guidance is ordinary extension advice — sorting, packing,
   shade, storage — not an agronomic expert system. Where a crop has a
   well-known handling quirk it is mentioned; otherwise the generic advice
   for that crop family is used.

Standard library only, matching the rest of the project.
"""
from __future__ import annotations


# --------------------------------------------------------------------------
# Grades
# --------------------------------------------------------------------------

GRADES = {
    "A": {
        "code": "A",
        "label": "Grade A",
        "summary": "Premium quality",
        "detail": "Even size, full colour, no visible damage, harvested very recently.",
    },
    "B": {
        "code": "B",
        "label": "Grade B",
        "summary": "Standard quality",
        "detail": "Mixed size or colour, minor blemishes, good for everyday household use.",
    },
    "C": {
        "code": "C",
        "label": "Grade C",
        "summary": "Lower / processing quality",
        "detail": "Uneven or small, visible marks, best suited to processing, pulp or bulk cooking.",
    },
}

GRADE_ORDER = ["A", "B", "C"]

# The four visible parameters a farmer can judge without any equipment.
QUALITY_PARAMETERS = {
    "size": {
        "label": "Size",
        "options": ["Large and even", "Mixed sizes", "Small"],
    },
    "colour": {
        "label": "Colour",
        "options": ["Full, uniform colour", "Partly coloured", "Pale or uneven"],
    },
    "damage": {
        "label": "Visible damage",
        "options": ["None visible", "A few marks", "Noticeable damage"],
    },
    "freshness": {
        "label": "Freshness", 
        "options": ["Harvested today", "1-2 days old", "3 days or older"],
    },
}

GRADE_SOURCES = {
    "farmer_declared": "Farmer declared",
    "fpo_verified": "FPO verified",
}


def grade_reference() -> dict:
    """Everything the UI needs to render the grading controls and legend."""
    return {
        "grades": [GRADES[code] for code in GRADE_ORDER],
        "parameters": [{"key": key, **value} for key, value in QUALITY_PARAMETERS.items()],
        "sources": GRADE_SOURCES,
        "note": "Grades are declared by the seller from visible parameters. An FPO can inspect a lot and record a verified grade. Neither is a government or laboratory certification.",
    }


def normalise_grade(value: str | None) -> str:
    """Accept 'A', 'grade a', 'Grade A - Premium' etc. Empty means ungraded."""
    text = str(value or "").strip().upper()
    if not text:
        return ""
    for code in GRADE_ORDER:
        if text == code or text.startswith(f"GRADE {code}") or text.startswith(f"{code} "):
            return code
    return ""


def suggest_grade(parameters: dict) -> str:
    """Suggest a grade from the four visible parameters.

    Deliberately transparent: each parameter scores 0/1/2 by how far down its
    option list the answer sits, and the worst single parameter caps the grade.
    A lot with one badly damaged parameter is not Grade A however good the rest.
    """
    scores = []
    for key, meta in QUALITY_PARAMETERS.items():
        answer = str(parameters.get(key, "") or "").strip()
        if not answer:
            continue
        options = meta["options"]
        scores.append(options.index(answer) if answer in options else 1)
    if not scores:
        return ""
    worst = max(scores)
    average = sum(scores) / len(scores)
    if worst == 0 and average < 0.4:
        return "A"
    if worst >= 2 or average >= 1.4:
        return "C"
    return "B"


def normalise_quality(payload: dict) -> dict:
    """Pull the quality block out of a listing payload, with a safe default."""
    parameters = {
        key: str(payload.get(f"quality_{key}", "") or "").strip()
        for key in QUALITY_PARAMETERS
    }
    grade = normalise_grade(payload.get("grade")) or suggest_grade(parameters)
    return {
        "grade": grade,
        "grade_source": "farmer_declared" if grade else "",
        "quality_size": parameters["size"],
        "quality_colour": parameters["colour"],
        "quality_damage": parameters["damage"],
        "quality_freshness": parameters["freshness"],
        "quality_notes": str(payload.get("quality_notes", "") or "").strip()[:400],
    }


def describe_quality(product: dict) -> dict:
    """Display-ready quality summary for a product row."""
    grade = normalise_grade(product.get("grade"))
    verified = bool(product.get("fpo_verified"))
    source = "fpo_verified" if verified else ("farmer_declared" if grade else "")
    return {
        "grade": grade,
        "grade_label": GRADES[grade]["label"] if grade else "Not graded",
        "grade_summary": GRADES[grade]["summary"] if grade else "Seller has not recorded a grade",
        "grade_source": source,
        "grade_source_label": GRADE_SOURCES.get(source, "Not graded"),
        "verified_by": product.get("verified_by") or "",
        "verified_at": product.get("verified_at") or "",
        "parameters": {
            "size": product.get("quality_size") or "",
            "colour": product.get("quality_colour") or "",
            "damage": product.get("quality_damage") or "",
            "freshness": product.get("quality_freshness") or "",
        },
        "notes": product.get("quality_notes") or "",
    }


# --------------------------------------------------------------------------
# Post-harvest handling
# --------------------------------------------------------------------------

# Five steps, in the order a farmer actually performs them. Each crop family
# overrides the wording where the handling genuinely differs.
_GENERIC_STEPS = [
    ("maturity", "Harvest at the right maturity", "Pick at the stage buyers expect. Over-ripe stock loses value fastest in transit."),
    ("sort", "Sort out damaged produce", "Remove cut, bruised or diseased pieces. One rotting piece spoils the produce around it."),
    ("pack", "Pack in suitable containers", "Use clean crates or ventilated bags. Avoid overfilling, which crushes the lower layer."),
    ("shade", "Keep out of the sun", "Move the lot into shade straight after harvest. Field heat is the single biggest cause of loss."),
    ("store", "Store correctly before dispatch", "Keep in a cool, ventilated place and dispatch as early as possible."),
]

_CROP_STEPS = {
    "tomato": {
        "maturity": ("Pick at the breaker stage", "For a day or more of travel, pick when colour is just turning rather than fully red."),
        "sort": ("Remove cracked and soft fruit", "Cracks and soft spots spread quickly in a crate. Sort them into a separate processing lot."),
        "pack": ("Pack shallow, not deep", "Use ventilated crates no more than 3-4 layers deep. Deep sacks crush the bottom layer."),
        "shade": ("Cool down before loading", "Leave in deep shade for an hour or two so field heat escapes before the crate is closed."),
        "store": ("Store cool, never cold", "Keep around 12-15°C. Below 10°C tomatoes lose flavour and develop pitting."),
    },
    "banana": {
        "maturity": ("Harvest at three-quarter maturity", "Cut when fingers are still angular. Fully rounded bunches ripen before they reach the buyer."),
        "sort": ("Remove damaged hands", "De-hand carefully and set aside bruised or latex-stained fingers."),
        "pack": ("Cushion every layer", "Line crates with paper or leaves. Banana skin bruises from very light knocks."),
        "shade": ("Never leave bunches in the sun", "Direct sun causes sunburn patches that show up as black marks two days later."),
        "store": ("Keep away from ripening fruit", "Store separately from ripe stock; the ethylene it releases will ripen the whole lot early."),
    },
    "capsicum": {
        "maturity": ("Pick firm and glossy", "Harvest when the fruit is firm with a bright surface, using a knife rather than pulling."),
        "sort": ("Set aside soft or shrivelled fruit", "Soft shoulders and shrivelled stems indicate the fruit will not survive transit."),
        "pack": ("Pack loosely with the stalk on", "Keep the stalk intact and avoid tight packing, which punctures neighbouring fruit."),
        "shade": ("Shade immediately", "Capsicum wilts and loses gloss within hours in direct sun."),
        "store": ("Store cool and humid", "Around 7-10°C with good humidity keeps it firm; very dry storage shrivels it."),
    },
    "brinjal": {
        "maturity": ("Harvest young and glossy", "Pick while the skin still shines. A dull skin means seeds have hardened."),
        "sort": ("Remove borer-damaged fruit", "Check for shot-hole damage near the calyx and separate affected fruit."),
        "pack": ("Keep the calyx intact", "Pack with the green cap on and avoid stacking heavily; the skin marks easily."),
        "shade": ("Move to shade at once", "Brinjal loses shine and firmness quickly in field heat."),
        "store": ("Store around 10-12°C", "Colder storage causes surface pitting within a couple of days."),
    },
    "onion": {
        "maturity": ("Harvest after tops fall", "Lift once around three-quarters of the tops have fallen over naturally."),
        "sort": ("Remove thick-necked and split bulbs", "Thick necks and doubles will not store; sell those first or separately."),
        "pack": ("Use ventilated mesh bags", "Onion needs airflow. Closed plastic sacks cause sweating and rot."),
        "shade": ("Cure in shade, not sun", "Cure for a few days in a shaded, airy place to dry the neck and outer skin."),
        "store": ("Store dry and airy", "Keep dry with free air movement. Moisture is what starts storage rot."),
    },
    "potato": {
        "maturity": ("Harvest after skin sets", "Wait until the skin does not rub off under thumb pressure."),
        "sort": ("Remove cut and greened tubers", "Cut tubers rot in storage and greened ones are not saleable for the table."),
        "pack": ("Handle gently into sacks", "Every drop bruises the tuber, and the bruise shows only after a week."),
        "shade": ("Keep out of light entirely", "Light turns potato green. Cover the heap as soon as it is lifted."),
        "store": ("Cure then store cool and dark", "Cure 10-14 days in shade so wounds heal, then store cool and dark."),
    },
    "leafy": {
        "maturity": ("Harvest early morning", "Cut before the day heats up, when the leaf is fullest of water."),
        "sort": ("Remove yellow and torn leaves", "Yellowing leaves make the whole bundle look old on the buyer's shelf."),
        "pack": ("Bundle loosely and keep moist", "Tight bundles heat up from inside. A light sprinkle of water helps."),
        "shade": ("Shade within minutes", "Leafy greens wilt faster than any other produce; minutes matter."),
        "store": ("Dispatch the same day", "Storage cannot save leafy vegetables. Plan to move them within hours."),
    },
    "wheat": {
        "maturity": ("Harvest at the right grain moisture", "Harvest when the grain is hard and moisture is near 14% or below."),
        "sort": ("Clean out chaff and stones", "Buyers discount a lot for foreign matter faster than for anything else."),
        "pack": ("Use clean, dry bags", "Reused fertiliser bags contaminate the lot and cost you the sale."),
        "shade": ("Protect from sudden rain", "Cover the heap on the threshing floor. Wet grain heats and moulds."),
        "store": ("Dry fully before storing", "Store below 14% moisture in a dry room to avoid mould and insect attack."),
    },
    "pulses": {
        "maturity": ("Harvest when pods dry evenly", "Harvest once most pods are dry, before they start shattering in the field."),
        "sort": ("Remove weevil-damaged grain", "Check for bore holes. A few infested grains will spread through a stored bag."),
        "pack": ("Bag clean and dry", "Use clean bags and keep them off the floor on a pallet or dry platform."),
        "shade": ("Dry in shade after threshing", "Slow shade drying prevents the splitting that harsh sun causes."),
        "store": ("Store dry and sealed", "Dry storage in sealed containers is the practical defence against storage pests."),
    },
    "fruit": {
        "maturity": ("Pick at transport maturity", "Pick slightly firm so the fruit ripens on the way to the buyer, not before."),
        "sort": ("Remove bruised and split fruit", "Split skin invites rot that spreads through the crate."),
        "pack": ("Cushion each layer", "Line the crate and separate layers with paper to absorb road shock."),
        "shade": ("Cool before closing the crate", "Trapped field heat ripens the whole crate unevenly."),
        "store": ("Store cool and dispatch early", "Move the lot early in the day and keep it out of direct heat."),
    },
}

_CROP_ALIASES = {
    "tomato": "tomato", "tomatoes": "tomato", "tamatar": "tomato", "टमाटर": "tomato", "टोमॅटो": "tomato",
    "banana": "banana", "bananas": "banana", "kela": "banana", "केला": "banana", "केळी": "banana",
    "capsicum": "capsicum", "shimla": "capsicum", "bell pepper": "capsicum", "मिर्च": "capsicum", "मिरची": "capsicum",
    "brinjal": "brinjal", "baingan": "brinjal", "eggplant": "brinjal", "बैंगन": "brinjal", "वांगे": "brinjal",
    "onion": "onion", "pyaz": "onion", "kanda": "onion", "प्याज": "onion", "कांदा": "onion",
    "potato": "potato", "aloo": "potato", "batata": "potato", "आलू": "potato", "बटाटा": "potato",
    "spinach": "leafy", "palak": "leafy", "methi": "leafy", "coriander": "leafy", "dhania": "leafy",
    "lettuce": "leafy", "leafy": "leafy", "greens": "leafy", "पालक": "leafy", "मेथी": "leafy",
    "wheat": "wheat", "gehu": "wheat", "gehun": "wheat", "गेहूं": "wheat", "गहू": "wheat",
    "rice": "wheat", "paddy": "wheat", "dhan": "wheat", "चावल": "wheat", "बाजरा": "wheat", "maize": "wheat", "makka": "wheat",
    "toor": "pulses", "tur": "pulses", "arhar": "pulses", "dal": "pulses", "daal": "pulses", "दाल": "pulses", "डाळ": "pulses",
    "chana": "pulses", "gram": "pulses", "moong": "pulses", "urad": "pulses", "masoor": "pulses", "lentil": "pulses",
    "mango": "fruit", "aam": "fruit", "grapes": "fruit", "angoor": "fruit", "papaya": "fruit",
    "guava": "fruit", "amrud": "fruit", "orange": "fruit", "santra": "fruit", "pomegranate": "fruit", "anar": "fruit",
}

_CATEGORY_FAMILIES = {"grains": "wheat", "pulses": "pulses", "fruits": "fruit"}


def crop_family(crop: str = "", category: str = "") -> str:
    """Map a free-text crop name (or failing that, a category) to a family."""
    text = str(crop or "").lower()
    for alias, family in _CROP_ALIASES.items():
        if alias in text:
            return family
    return _CATEGORY_FAMILIES.get(str(category or "").strip().lower(), "")


def checklist_for(crop: str = "", category: str = "") -> dict:
    """The 5-step post-harvest checklist, adapted to the crop where useful."""
    family = crop_family(crop, category)
    overrides = _CROP_STEPS.get(family, {})
    steps = []
    for key, title, detail in _GENERIC_STEPS:
        override = overrides.get(key)
        steps.append({
            "key": key,
            "title": override[0] if override else title,
            "detail": override[1] if override else detail,
            "tailored": bool(override),
        })
    return {
        "crop": str(crop or "").strip(),
        "family": family,
        "tailored": bool(overrides),
        "steps": steps,
        "note": "Following these five steps before dispatch is the cheapest way to cut post-harvest loss."
                + (" Steps below are adapted to this crop." if overrides else ""),
    }


def checklist_progress(crop: str, completed: list) -> dict:
    """Combine the checklist with the steps a farmer has already ticked."""
    checklist = checklist_for(crop)
    done = {str(item) for item in (completed or [])}
    for step in checklist["steps"]:
        step["done"] = step["key"] in done
    checklist["completed_count"] = sum(1 for step in checklist["steps"] if step["done"])
    checklist["total_steps"] = len(checklist["steps"])
    return checklist


# --------------------------------------------------------------------------
# Disputes
# --------------------------------------------------------------------------

DISPUTE_STATUSES = {
    "none": "No dispute",
    "raised": "Dispute raised",
    "under_review": "Under review",
    "resolved": "Resolved",
}

DISPUTE_REASONS = [
    "Grade lower than listed",
    "Produce damaged in transit",
    "Quantity short",
    "Not fresh on arrival",
    "Wrong item delivered",
    "Other",
]


def validate_dispute(payload: dict) -> dict:
    reason = str(payload.get("reason", "") or "").strip()
    if not reason:
        raise ValueError("Choose what the problem is before raising a dispute.")
    if reason not in DISPUTE_REASONS:
        raise ValueError("Choose one of the listed dispute reasons.")
    detail = str(payload.get("detail", "") or "").strip()
    if len(detail) > 800:
        detail = detail[:800]
    return {"reason": reason, "detail": detail}
