"""Weather risk rules and route recommendation, taken from the assignment."""

LOW = 0
MODERATE = 1
HIGH = 2
SEVERE = 3
NO_TRAVEL = 4

RISK_NAMES = ["Low", "Moderate", "High", "Severe", "No Travel"]


def wind_risk(wind_mph, load_weight_lb):
    if wind_mph >= 55:
        return NO_TRAVEL

    if wind_mph >= 45:
        if load_weight_lb > 30000:
            return NO_TRAVEL
        return SEVERE

    if wind_mph >= 35:
        if load_weight_lb > 40000:
            return SEVERE
        return HIGH

    if wind_mph >= 25:
        return MODERATE

    return LOW


def rain_risk(rain_in_per_hour):
    if rain_in_per_hour > 1.00:
        return NO_TRAVEL
    if rain_in_per_hour >= 0.50:
        return SEVERE
    if rain_in_per_hour >= 0.25:
        return HIGH
    if rain_in_per_hour >= 0.10:
        return MODERATE
    return LOW


def snow_risk(snow_in_per_hour):
    if snow_in_per_hour > 3.0:
        return NO_TRAVEL
    if snow_in_per_hour >= 2.0:
        return SEVERE
    if snow_in_per_hour >= 1.0:
        return HIGH
    if snow_in_per_hour >= 0.5:
        return MODERATE
    return LOW


def checkpoint_risk(wind_mph, rain_in, snow_in, load_weight_lb):
    """The risk at a checkpoint is the worst of wind, rain and snow."""
    return max(
        wind_risk(wind_mph, load_weight_lb),
        rain_risk(rain_in),
        snow_risk(snow_in),
    )


def summarize_route(checkpoints):
    """
    checkpoints is a list like [{"mile": 0, "risk": 1}, ...] in driving order.
    Between two checkpoints, each one covers half of the distance.
    """
    miles = [0.0] * len(RISK_NAMES)

    for start, end in zip(checkpoints, checkpoints[1:]):
        half = (end["mile"] - start["mile"]) / 2
        miles[start["risk"]] += half
        miles[end["risk"]] += half

    total_miles = sum(miles)

    # Average risk is weighted by miles, on the scale 0 (Low) to 4 (No Travel)
    average_risk = 0
    if total_miles > 0:
        weighted = sum(level * distance for level, distance in enumerate(miles))
        average_risk = weighted / total_miles

    worst_risk = max(point["risk"] for point in checkpoints)

    return {
        "moderateMiles": round(miles[MODERATE], 1),
        "highMiles": round(miles[HIGH], 1),
        "severeMiles": round(miles[SEVERE], 1),
        "noTravelMiles": round(miles[NO_TRAVEL], 1),
        "averageRisk": round(average_risk, 2),
        "worstRisk": RISK_NAMES[worst_risk],
        "isSafe": worst_risk < NO_TRAVEL,
    }


def ranking_key(route):
    """Python compares tuples item by item, which gives the priority order."""
    summary = route["summary"]
    return (
        summary["severeMiles"],
        summary["highMiles"],
        summary["averageRisk"],
        route["durationHours"],
    )


def recommend_route(routes):
    """A route with any No Travel checkpoint is never recommended."""
    safe_routes = [route for route in routes if route["summary"]["isSafe"]]

    if not safe_routes:
        return {
            "routeId": None,
            "reason": "Every route has No Travel conditions. Try a later departure time.",
        }

    ranked = sorted(safe_routes, key=ranking_key)
    best = ranked[0]

    if len(ranked) == 1:
        reason = "It is the only route without No Travel conditions."
        if len(routes) == 1:
            reason = "It is the only route available and it has no No Travel conditions."
    else:
        labels = [
            "fewest Severe miles",
            "fewest High miles",
            "lowest average risk",
            "shortest travel time",
        ]
        best_key = ranking_key(best)
        next_key = ranking_key(ranked[1])

        reason = "The top routes are equal on risk and travel time."
        for label, first, second in zip(labels, best_key, next_key):
            if first != second:
                reason = f"It has the {label} among the safe routes."
                break

    return {"routeId": best["id"], "reason": reason}
