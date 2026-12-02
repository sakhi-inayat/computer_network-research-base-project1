import tempfile
import unittest
from pathlib import Path

import app as portal


VALID_OPPORTUNITY = {
    "title": "AI for health",
    "description": "Study image analysis with faculty.",
    "research_area": "Artificial Intelligence",
    "faculty_name": "Dr. Example",
    "department": "Computer Science",
    "required_skills": "Python, statistics",
    "available_positions": 2,
    "application_deadline": "2026-12-15",
}


class OpportunityApiTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.original_database = portal.DATABASE
        portal.DATABASE = Path(self.temp_dir.name) / "test.db"
        self.app = portal.create_app()
        self.app.config["TESTING"] = True
        self.client = self.app.test_client()

    def tearDown(self) -> None:
        portal.DATABASE = self.original_database
        self.temp_dir.cleanup()

    def create_opportunity(self, **overrides: object) -> dict:
        payload = {**VALID_OPPORTUNITY, **overrides}
        response = self.client.post("/api/opportunities", json=payload)
        self.assertEqual(response.status_code, 201)
        return response.get_json()

    def test_create_list_and_get_opportunity(self) -> None:
        created = self.create_opportunity()
        self.assertEqual(created["status"], "Open")
        self.assertEqual(self.client.get("/api/opportunities").get_json(), [created])
        response = self.client.get(f"/api/opportunities/{created['id']}")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["title"], VALID_OPPORTUNITY["title"])

    def test_update_supports_partial_fields_and_status(self) -> None:
        created = self.create_opportunity()
        response = self.client.put(
            f"/api/opportunities/{created['id']}",
            json={"status": "Closed", "available_positions": 1},
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["status"], "Closed")
        self.assertEqual(response.get_json()["available_positions"], 1)

    def test_delete_and_missing_id_return_not_found(self) -> None:
        created = self.create_opportunity()
        self.assertEqual(
            self.client.delete(f"/api/opportunities/{created['id']}").status_code,
            200,
        )
        self.assertEqual(
            self.client.get(f"/api/opportunities/{created['id']}").status_code,
            404,
        )
        self.assertEqual(self.client.delete("/api/opportunities/900").status_code, 404)

    def test_missing_fields_are_rejected(self) -> None:
        response = self.client.post(
            "/api/opportunities", json={"title": "Incomplete opportunity"}
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn("Missing required", response.get_json()["error"])

    def test_invalid_values_are_rejected(self) -> None:
        response = self.client.post(
            "/api/opportunities",
            json={**VALID_OPPORTUNITY, "available_positions": 0},
        )
        self.assertEqual(response.status_code, 400)

        response = self.client.post(
            "/api/opportunities",
            json={**VALID_OPPORTUNITY, "application_deadline": "not-a-date"},
        )
        self.assertEqual(response.status_code, 400)

    def test_bad_json_body_is_rejected(self) -> None:
        response = self.client.post(
            "/api/opportunities",
            data="not json",
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 400)


if __name__ == "__main__":
    unittest.main()
