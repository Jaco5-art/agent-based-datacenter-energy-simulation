import unittest

from datacenter_abm.simulator import SimulationConfig, simulate


class SimulatorTests(unittest.TestCase):
    def test_fixed_seed_is_reproducible(self) -> None:
        config = SimulationConfig(num_servers=8, num_services=40, steps=5, seed=7)
        self.assertEqual(simulate(config, False), simulate(config, False))

    def test_result_is_finite_and_tracks_capacity(self) -> None:
        result = simulate(
            SimulationConfig(num_servers=6, num_services=30, steps=3, seed=2),
            use_migration=True,
        )
        self.assertGreater(result.energy_kwh, 0)
        self.assertLessEqual(result.peak_utilization, 1.0 + 1e-12)
        self.assertGreaterEqual(result.migrations, 0)


if __name__ == "__main__":
    unittest.main()
