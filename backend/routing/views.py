import math
from datetime import datetime, timedelta, timezone

from rest_framework.decorators import api_view
from rest_framework.response import Response

from . import services

MAX_LOAD_LB = 80000


@api_view(["GET"])
def health_check(request):
    return Response({
        "status": "success",
        "message": "Weather-Aware Truck Routing API is running."
    })


def read_trip(data):
    """Check the form values. Raises ValueError with a message for the user."""
    if not isinstance(data, dict):
        raise ValueError("Send the trip details as a JSON object.")

    origin = str(data.get("origin") or "").strip()
    destination = str(data.get("destination") or "").strip()

    if not origin or not destination:
        raise ValueError("Enter both an origin and a destination.")
    if len(origin) > 200 or len(destination) > 200:
        raise ValueError("Origin and destination must be under 200 characters.")

    try:
        departure = datetime.strptime(
            str(data.get("departureTime")), "%Y-%m-%dT%H:%M"
        )
    except ValueError:
        raise ValueError("Enter a valid departure date and time.")

    # The time is local to the origin, which can be up to 12 hours behind UTC
    now_utc = datetime.now(timezone.utc).replace(tzinfo=None)
    if departure < now_utc - timedelta(hours=12):
        raise ValueError("Departure time cannot be in the past.")

    try:
        load_weight = float(data.get("loadWeight"))
    except (TypeError, ValueError):
        raise ValueError("Enter the load weight in pounds.")

    if not math.isfinite(load_weight) or not 0 <= load_weight <= MAX_LOAD_LB:
        raise ValueError(f"Load weight must be between 0 and {MAX_LOAD_LB:,} lb.")

    return origin, destination, departure, load_weight


@api_view(["POST"])
def plan_routes(request):
    try:
        origin_text, destination_text, departure, load_weight = read_trip(
            request.data
        )
    except ValueError as error:
        return Response({"error": str(error)}, status=400)

    try:
        origin = services.geocode(origin_text)
        destination = services.geocode(destination_text)
        routes = services.get_truck_routes(
            origin, destination, departure, load_weight
        )
    except services.RoutingError as error:
        return Response({"error": str(error)}, status=error.status_code)

    return Response({
        "origin": origin,
        "destination": destination,
        "routes": routes,
    })
