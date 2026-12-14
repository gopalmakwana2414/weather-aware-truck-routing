"""Calls to the TomTom APIs (geocoding and truck routing)."""

import logging
import os
from urllib.parse import quote

import requests

logger = logging.getLogger(__name__)

TOMTOM_URL = "https://api.tomtom.com"
COUNTRY = "US"
METERS_PER_MILE = 1609.344
KG_PER_POUND = 0.45359237

# The user gives only the load, so we assume an empty tractor-trailer weight
EMPTY_TRUCK_LB = 35000
MAX_GROSS_LB = 80000

# Long routes have thousands of points, which makes the map slow
MAX_MAP_POINTS = 2000


class RoutingError(Exception):
    def __init__(self, message, status_code=502):
        super().__init__(message)
        self.status_code = status_code


def call_tomtom(path, params):
    api_key = os.getenv("TOMTOM_API_KEY")
    if not api_key:
        raise RoutingError("The server is missing its TomTom API key.", 500)

    try:
        response = requests.get(
            TOMTOM_URL + path, params={**params, "key": api_key}, timeout=20
        )
    except requests.RequestException as error:
        # The full error text contains the URL with the key, so log only the type
        logger.warning("TomTom request failed: %s", type(error).__name__)
        raise RoutingError("Could not reach the routing service. Please try again.")

    if response.status_code == 403:
        raise RoutingError("The routing service rejected the server's API key.")
    if response.status_code == 429:
        raise RoutingError("Routing limit reached. Please try again shortly.", 503)
    if response.status_code == 400:
        raise RoutingError(
            "No truck route could be built. Check that the departure time is in "
            "the future and both places can be reached by road.",
            400,
        )
    if response.status_code != 200:
        logger.warning("TomTom returned status %s", response.status_code)
        raise RoutingError("The routing service returned an error.")

    try:
        return response.json()
    except ValueError:
        raise RoutingError("The routing service sent an unreadable response.")


def geocode(place):
    """Turn a place name into latitude and longitude."""
    query = quote(place.replace("/", " "), safe="")
    data = call_tomtom(
        f"/search/2/geocode/{query}.json", {"limit": 1, "countrySet": COUNTRY}
    )

    if not data.get("results"):
        raise RoutingError(
            f"Could not find '{place}'. Try a US city with its state.", 400
        )

    result = data["results"][0]
    return {
        "name": result["address"]["freeformAddress"],
        "lat": result["position"]["lat"],
        "lon": result["position"]["lon"],
    }


def thin_points(points):
    """Keep every nth point, and always keep the last one."""
    step = len(points) // MAX_MAP_POINTS + 1
    thinned = points[::step]

    if thinned[-1] != points[-1]:
        thinned.append(points[-1])

    return thinned


def get_truck_routes(origin, destination, departure_time, load_weight_lb):
    """Ask for the fastest truck route plus up to two alternatives."""
    gross_lb = min(EMPTY_TRUCK_LB + load_weight_lb, MAX_GROSS_LB)
    locations = (
        f"{origin['lat']},{origin['lon']}:{destination['lat']},{destination['lon']}"
    )

    data = call_tomtom(
        f"/routing/1/calculateRoute/{locations}/json",
        {
            "travelMode": "truck",
            "vehicleCommercial": "true",
            "vehicleWeight": round(gross_lb * KG_PER_POUND),
            "maxAlternatives": 2,
            # Without a time zone, TomTom uses the origin's local time
            "departAt": departure_time.strftime("%Y-%m-%dT%H:%M:%S"),
        },
    )

    routes = []
    for number, route in enumerate(data.get("routes", []), start=1):
        summary = route["summary"]
        points = [
            [point["latitude"], point["longitude"]]
            for leg in route["legs"]
            for point in leg["points"]
        ]

        routes.append({
            "id": number,
            "name": f"Route {number}",
            "distanceMiles": round(summary["lengthInMeters"] / METERS_PER_MILE, 1),
            "durationHours": round(summary["travelTimeInSeconds"] / 3600, 2),
            "departureTime": summary["departureTime"],
            "arrivalTime": summary["arrivalTime"],
            "geometry": thin_points(points),
        })

    if not routes:
        raise RoutingError("No truck route was found between these places.", 404)

    return routes
