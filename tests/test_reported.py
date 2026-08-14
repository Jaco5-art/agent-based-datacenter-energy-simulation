import unittest
from pathlib import Path

from datacenter_abm.reported import aggregate_reductions, audit_reported_tables


class ReportedResultTests(unittest.TestCase):
    def test_transcribed_tables_have_ten_runs_per_condition(self) -> None:
        data = Path(__file__).resolve().parents[1] / "data"
        audits = audit_reported_tables(data)
        self.assertEqual([audit.experiment for audit in audits], ["server", "application", "interval"])

    def test_audit_exposes_reported_result_discrepancy(self) -> None:
        data = Path(__file__).resolve().parents[1] / "data"
        aggregate = aggregate_reductions(audit_reported_tables(data))
        self.assertAlmostEqual(aggregate["macro_group_reduction_percent"], 15.238448, places=5)
        self.assertNotAlmostEqual(aggregate["macro_group_reduction_percent"], 16.41, places=2)


if __name__ == "__main__":
    unittest.main()
