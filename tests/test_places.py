import json
import unittest
from io import BytesIO
from unittest.mock import patch

from backend.places import point, search
import server


class PlaceTests(unittest.TestCase):
    def test_rejects_invalid_inputs(self):
        for lat, lon in [(91, 0), (0, -181), (float("nan"), 10), (True, 0), ("12", 0)]:
            with self.assertRaises(ValueError):
                point(dict(name="Test",latitude=lat,longitude=lon))

    def test_filters_fields(self):
        clean = point(dict(name="Ground", latitude=18, longitude=73, pm25=999))
        self.assertNotIn("pm25", clean)

    @patch("backend.places.urlopen")
    def test_photon_order_cache_and_no_credentials(self, request):
        search.cache_clear()
        response = dict(features=[dict(properties=dict(name="Ground", county="Test county",
            postcode="123456", osm_value="stadium"), geometry=dict(coordinates=[73,18]))])
        request.return_value = BytesIO(json.dumps(response).encode())
        result = search("cricket ground")
        self.assertEqual(result[0]["latitude"], 18)
        self.assertEqual(result[0]["longitude"], 73)
        self.assertIn("Test county", result[0]["region"])
        self.assertEqual(result, search("cricket ground"))
        request.assert_called_once()
        self.assertIsNone(request.call_args.args[0].get_header("X-api-key"))

    @patch("server.search", return_value=[])
    def test_search_route(self, lookup):
        self.assertEqual(server.handle_post("/api/search", {"query": "  Pune "}, "key"), {"places": []})
        lookup.assert_called_once_with("Pune")

    def test_only_finder_routes(self):
        self.assertEqual(set(server.POST_ROUTES), {"/api/search", "/api/nearby"})
