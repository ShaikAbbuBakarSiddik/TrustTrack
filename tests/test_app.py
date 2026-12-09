import os
import tempfile
import unittest

import project


class TrustTrackTestCase(unittest.TestCase):
    def setUp(self):
        self.temp_directory = tempfile.TemporaryDirectory()
        project.DATABASE = os.path.join(self.temp_directory.name, "test.db")
        project.init_db()
        self.client = project.app.test_client()

    def tearDown(self):
        self.temp_directory.cleanup()

    def test_dashboard_and_evidence_api(self):
        dashboard = self.client.get("/api/dashboard")
        self.assertEqual(dashboard.status_code, 200)

        evidence = self.client.get("/api/evidence")
        self.assertEqual(evidence.status_code, 200)
        self.assertGreaterEqual(len(evidence.get_json()), 3)

    def test_create_and_delete_evidence(self):
        response = self.client.post("/api/evidence", json={
            "title": "Penetration test report",
            "ai_system": "Support Copilot",
            "framework": "ISO 27001",
            "control": "A.8.8 Vulnerability management",
            "owner": "Alex Morgan",
            "status": "Approved",
            "risk": "Medium",
            "evidence_date": "2026-12-08",
            "artifact_url": "https://example.com/report",
            "notes": "No critical findings.",
        })
        self.assertEqual(response.status_code, 201)
        evidence_id = response.get_json()["id"]

        delete_response = self.client.delete(f"/api/evidence/{evidence_id}")
        self.assertEqual(delete_response.status_code, 204)

    def test_create_evidence_rejects_invalid_input(self):
        response = self.client.post("/api/evidence", json=[])
        self.assertEqual(response.status_code, 400)

        response = self.client.post("/api/evidence", json={
            "title": "Invalid status",
            "ai_system": "Support Copilot",
            "framework": "ISO 27001",
            "control": "A.8.8",
            "owner": "Alex Morgan",
            "status": "Complete",
            "risk": "Medium",
            "evidence_date": "2026-12-08",
        })
        self.assertEqual(response.status_code, 400)


if __name__ == "__main__":
    unittest.main()
