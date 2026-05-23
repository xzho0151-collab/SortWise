# fast_pass.py

"""
    Runs the Fast Pass decision rules.

    Fast Pass is only for obvious cases. Anything uncertain should be sent
    to Detailed Assessment, Recovery Assessment, or Manager Review.

    Example input:

    garment = {
        "garment_id": "G001",
        "category": "jacket",
        "condition": "good",
        "season": "current",
        "clean_dry": "yes",
        "safety_condition": "yes"
    }

    Example output:

    {
        "garment_id": "G001",
        "stage": "Fast Pass",
        "final": True,
        "recommended_pathway": "Sell Now",
        "next_stage": None,
        "confidence": "High",
        "reason": "The garment is safe, clean, in good condition, and suitable for current use.",
        "next_physical_location": "Shop Floor Rack",
        "requested_fields": [],
        "category": "jacket"
    }
"""

# Maps each recommendation to the physical place where staff should move the garment.
PATHWAY_LOCATIONS = {
    "Sell Now": "Shop Floor Rack",
    "Store for Season": "Seasonal Storage",
    "Manager Review": "Review Box",
    "Manager Review / Safety Check": "Review Box",
    "Detailed Assessment": "Detailed Assessment Form",
    "Recovery Assessment": "Recovery Assessment Bin"
}


def toLowerCase_text(value):
    """
    Converts form input into consistent lowercase text.
    If the field is empty, treat it as 'unsure'.
    """
    if value is None:
        return "unsure"

    return str(value).strip().lower()


def make_final_recommendation(garment_id, pathway, confidence, reason, category):
    """
    Creates the final Fast Pass recommendation.
    This means the item does not need another assessment stage.
    """
    return {
        "garment_id": garment_id,
        "stage": "Fast Pass",
        "final": True,
        "recommended_pathway": pathway,
        "next_stage": None,
        "confidence": confidence,
        "reason": reason,
        "next_physical_location": PATHWAY_LOCATIONS.get(pathway),
        "requested_fields": [],
        "category": category
    }


def request_next_stage(garment_id, next_stage, confidence, reason, requested_fields, category):
    """
    Sends the item to the next assessment stage when Fast Pass is not enough.
    """
    return {
        "garment_id": garment_id,
        "stage": "Fast Pass",
        "final": False,
        "recommended_pathway": None,
        "next_stage": next_stage,
        "confidence": confidence,
        "reason": reason,
        "next_physical_location": PATHWAY_LOCATIONS.get(next_stage),
        "requested_fields": requested_fields,
        "category": category
    }


def run_fast_pass(garment):
    """
    Runs the Fast Pass decision rules.

    Fast Pass is only for obvious cases.
    Anything uncertain should be sent to Detailed Assessment,
    Recovery Assessment, or Manager Review.
    """

    garment_id = garment.get("garment_id", "UNKNOWN")

    category = toLowerCase_text(garment.get("category"))
    condition = toLowerCase_text(garment.get("condition"))
    season = toLowerCase_text(garment.get("season"))
    clean_dry = toLowerCase_text(garment.get("clean_dry"))
    safety_condition = toLowerCase_text(garment.get("safety_condition"))

    # Safety is checked first. Unsafe items should not continue through normal sorting.
    if safety_condition == "no" or condition == "unsafe":
        return make_final_recommendation(
            garment_id,
            "Manager Review / Safety Check",
            "High",
            "The garment is not safe for normal sorting.",
            category
        )

    if safety_condition == "unsure":
        return make_final_recommendation(
            garment_id,
            "Manager Review",
            "Medium",
            "The safety condition is uncertain and needs manager review.",
            category
        )

    # Cleanliness is also required before normal resale or storage decisions.
    if clean_dry == "no":
        return make_final_recommendation(
            garment_id,
            "Manager Review / Safety Check",
            "High",
            "The garment is not clean and dry.",
            category
        )

    if clean_dry == "unsure":
        return make_final_recommendation(
            garment_id,
            "Manager Review",
            "Medium",
            "Cleanliness or dryness is uncertain and needs review.",
            category
        )

    # From this point, Fast Pass only continues if the item is safe, clean, and dry.
    safe_and_clean = safety_condition == "yes" and clean_dry == "yes"

    # Good-quality items that are suitable now can go straight to the shop floor.
    if safe_and_clean:
        if condition in ["excellent", "good"]:
            if season in ["current", "all-season", "workwear", "formal"]:
                return make_final_recommendation(
                    garment_id,
                    "Sell Now",
                    "High",
                    "The garment is safe, clean, in good condition, and suitable for current use.",
                    category
                )

    # Good-quality items that are out of season should be stored instead of displayed.
    if safe_and_clean:
        if condition in ["excellent", "good"] and season == "off-season":
            return make_final_recommendation(
                garment_id,
                "Store for Season",
                "High",
                "The garment is safe, clean, and in good condition, but it is currently off-season.",
                category
            )

    # Fair-condition items need more detail before deciding resale or repair.
    if safe_and_clean and condition == "fair":
        return request_next_stage(
            garment_id,
            "Detailed Assessment",
            "Medium",
            "The garment is safe and clean, but fair condition requires more detailed assessment.",
            [
                "damage_type",
                "damage_severity",
                "damage_visibility",
                "repair_effort"
            ],
            category
        )

    # Poor-condition items are unlikely to go straight to resale.
    # They should be checked for recovery suitability.
    if safe_and_clean and condition == "poor":
        return request_next_stage(
            garment_id,
            "Recovery Assessment",
            "Medium",
            "The garment is safe and clean, but poor condition makes it unsuitable for direct resale.",
            [
                "label_readable",
                "main_fibre",
                "contains_spandex",
                "trims_accessories",
                "recovery_partner_accepts"
            ],
            category
        )

    # If the item does not match any clear Fast Pass rule, avoid guessing.
    return make_final_recommendation(
        garment_id,
        "Manager Review",
        "Low",
        "The garment does not match a clear Fast Pass rule.",
        category
    )