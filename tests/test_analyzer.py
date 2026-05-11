import unittest

from analyzer import InspectionRecord, VehicleAuditAnalyzer


class VehicleAuditAnalyzerTest(unittest.TestCase):
    def setUp(self):
        self.analyzer = VehicleAuditAnalyzer()

    def test_matching_record_passes(self):
        record = InspectionRecord(
            plate="ABC-1234",
            brand="Toyota",
            body_type="轎式",
            color="白",
            headlight="on",
            brake_light="on",
            turn_signal="off",
            camera_count=4,
        )
        result = self.analyzer.analyze(record)
        self.assertEqual(result.status, "通過")
        self.assertEqual(result.score, 100)
        self.assertEqual(result.findings, ())

    def test_mismatched_ai_observation_requires_review(self):
        record = InspectionRecord(
            plate="XYZ-8888",
            brand="Honda",
            body_type="旅行式",
            color="黑",
            headlight="on",
            brake_light="on",
            turn_signal="left",
            camera_count=3,
            ai_brand="Nissan",
            ai_color="灰",
            ai_brake_light="off",
        )
        result = self.analyzer.analyze(record)
        fields = {finding.field for finding in result.findings}
        self.assertEqual(result.status, "高風險")
        self.assertIn("brand", fields)
        self.assertIn("color", fields)
        self.assertIn("brake_light", fields)
        self.assertIn("camera_count", fields)


if __name__ == "__main__":
    unittest.main()
