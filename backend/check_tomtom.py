import os
import requests
from dotenv import load_dotenv

load_dotenv(".env")
key = os.getenv("TOMTOM_API_KEY", "")
print("Key found:", bool(key), "| length:", len(key))

def check(name, path, params):
    response = requests.get("https://api.tomtom.com" + path,
                            params={**params, "key": key}, timeout=20)
    text = response.text[:400]
    if key:
        text = text.replace(key, "***")
    print(f"\n{name}: status {response.status_code}\n{text}")

check("GEOCODE", "/search/2/geocode/Chicago%2C%20IL.json",
      {"limit": 1, "countrySet": "US"})
check("ROUTE", "/routing/1/calculateRoute/41.8781,-87.6298:39.7392,-104.9903/json",
      {"travelMode": "truck", "maxAlternatives": 2, "routeRepresentation": "summaryOnly"})
