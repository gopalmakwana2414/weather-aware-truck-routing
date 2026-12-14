from django.test import SimpleTestCase

from . import risk


class WindRiskTests(SimpleTestCase):
    def test_wind_boundaries_with_light_load(self):
        cases = [
            (24.9, risk.LOW),
            (25, risk.MODERATE),
            (34.9, risk.MODERATE),
            (35, risk.HIGH),
            (44.9, risk.HIGH),
            (45, risk.SEVERE),
            (54.9, risk.SEVERE),
            (55, risk.NO_TRAVEL),
        ]
        for wind, expected in cases:
            with self.subTest(wind=wind):
                self.assertEqual(risk.wind_risk(wind, 20000), expected)

    def test_45_mph_stops_loads_over_30000(self):
        self.assertEqual(risk.wind_risk(45, 30000), risk.SEVERE)
        self.assertEqual(risk.wind_risk(45, 30001), risk.NO_TRAVEL)

    def test_35_mph_is_severe_for_loads_over_40000(self):
        self.assertEqual(risk.wind_risk(35, 40000), risk.HIGH)
        self.assertEqual(risk.wind_risk(35, 40001), risk.SEVERE)

    def test_55_mph_stops_any_load(self):
        self.assertEqual(risk.wind_risk(55, 0), risk.NO_TRAVEL)


class RainAndSnowTests(SimpleTestCase):
    def test_rain_boundaries(self):
        cases = [
            (0.09, risk.LOW),
            (0.10, risk.MODERATE),
            (0.25, risk.HIGH),
            (0.50, risk.SEVERE),
            (1.00, risk.SEVERE),
            (1.01, risk.NO_TRAVEL),
        ]
        for rain, expected in cases:
            with self.subTest(rain=rain):
                self.assertEqual(risk.rain_risk(rain), expected)

    def test_snow_boundaries(self):
        cases = [
            (0.49, risk.LOW),
            (0.5, risk.MODERATE),
            (1.0, risk.HIGH),
            (2.0, risk.SEVERE),
            (3.0, risk.SEVERE),
            (3.01, risk.NO_TRAVEL),
        ]
        for snow, expected in cases:
            with self.subTest(snow=snow):
                self.assertEqual(risk.snow_risk(snow), expected)

    def test_worst_condition_wins(self):
        self.assertEqual(risk.checkpoint_risk(10, 0.3, 0, 20000), risk.HIGH)


class SummaryTests(SimpleTestCase):
    def test_miles_are_split_between_checkpoints(self):
        summary = risk.summarize_route([
            {"mile": 0, "risk": risk.LOW},
            {"mile": 50, "risk": risk.SEVERE},
            {"mile": 60, "risk": risk.LOW},
        ])
        self.assertEqual(summary["severeMiles"], 30)
        self.assertEqual(summary["averageRisk"], 1.5)
        self.assertEqual(summary["worstRisk"], "Severe")
        self.assertTrue(summary["isSafe"])


def make_route(route_id, severe=0, high=0, average=0, hours=10, safe=True):
    return {
        "id": route_id,
        "durationHours": hours,
        "summary": {
            "severeMiles": severe,
            "highMiles": high,
            "averageRisk": average,
            "isSafe": safe,
        },
    }


class RecommendationTests(SimpleTestCase):
    def assert_winner(self, routes, expected_id):
        self.assertEqual(risk.recommend_route(routes)["routeId"], expected_id)

    def test_severe_miles_come_first(self):
        self.assert_winner(
            [make_route(1, severe=10), make_route(2, high=200, hours=20)], 2
        )

    def test_then_high_miles(self):
        self.assert_winner(
            [make_route(1, high=20), make_route(2, high=10, average=2)], 2
        )

    def test_then_average_risk(self):
        self.assert_winner(
            [make_route(1, average=1.0), make_route(2, average=0.5, hours=20)], 2
        )

    def test_then_travel_time(self):
        self.assert_winner([make_route(1, hours=12), make_route(2, hours=11)], 2)

    def test_unsafe_route_is_never_picked(self):
        self.assert_winner(
            [make_route(1, safe=False), make_route(2, severe=100)], 2
        )

    def test_no_safe_route(self):
        self.assert_winner([make_route(1, safe=False)], None)
