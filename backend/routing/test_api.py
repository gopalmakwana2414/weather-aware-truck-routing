import os
from datetime import datetime, timedelta
from unittest.mock import Mock, patch

import requests
from django.test import SimpleTestCase


def fake_response(data, status=200):
    return Mock(status_code=status, json=Mock(return_value=data))


PLACE = fake_response({
    "results": [{
        "address": {"freeformAddress": "Chicago, IL"},
        "position": {"lat": 41.88, "lon": -87.63},
    }]
})

ROUTE = {
    "summary": {
        "lengthInMeters": 160934,
        "travelTimeInSeconds": 7200,
        "departureTime": "2030-01-01T08:00:00-06:00",
        "arrivalTime": "2030-01-01T10:00:00-06:00",
    },
    "legs": [{"points": [
        {"latitude": 41.88, "longitude": -87.63},
        {"latitude": 40.00, "longitude": -88.00},
    ]}],
}


@patch.dict(os.environ, {"TOMTOM_API_KEY": "secret-test-key"})
class PlanRoutesTests(SimpleTestCase):
    def post(self, **changes):
        tomorrow = datetime.now() + timedelta(days=1)
        body = {
            "origin": "Chicago, IL",
            "destination": "Denver, CO",
            "departureTime": tomorrow.strftime("%Y-%m-%dT%H:%M"),
            "loadWeight": 30000,
            **changes,
        }
        return self.client.post("/api/routes/", body, content_type="application/json")

    def test_bad_inputs_are_rejected(self):
        for changes in [
            {"origin": "  "},
            {"departureTime": "tomorrow"},
            {"departureTime": "2020-01-01T10:00"},
            {"loadWeight": -1},
            {"loadWeight": "nan"},
            {"loadWeight": None},
        ]:
            with self.subTest(changes=changes):
                self.assertEqual(self.post(**changes).status_code, 400)

    @patch("routing.services.requests.get")
    def test_returns_routes_in_miles(self, get):
        get.side_effect = [PLACE, PLACE, fake_response({"routes": [ROUTE, ROUTE]})]

        response = self.post()

        self.assertEqual(response.status_code, 200)
        routes = response.json()["routes"]
        self.assertEqual(len(routes), 2)
        self.assertEqual(routes[0]["distanceMiles"], 100.0)
        self.assertEqual(routes[0]["geometry"][0], [41.88, -87.63])

        params = get.call_args.kwargs["params"]
        self.assertEqual(params["travelMode"], "truck")
        self.assertEqual(params["vehicleWeight"], 29484)  # 65,000 lb in kg

    @patch("routing.services.requests.get")
    def test_unknown_place(self, get):
        get.return_value = fake_response({"results": []})
        self.assertEqual(self.post().status_code, 400)

    @patch("routing.services.requests.get")
    def test_errors_never_show_the_key(self, get):
        for failure in [
            fake_response({}, status=403),
            requests.ConnectionError("url?key=secret-test-key"),
        ]:
            get.side_effect = [failure]
            response = self.post()
            self.assertEqual(response.status_code, 502)
            self.assertNotIn("secret-test-key", response.content.decode())

    def test_missing_key(self):
        with patch.dict(os.environ, {"TOMTOM_API_KEY": ""}):
            self.assertEqual(self.post().status_code, 500)
