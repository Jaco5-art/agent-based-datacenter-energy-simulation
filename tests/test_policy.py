import unittest

from datacenter_abm.models import Server, Service
from datacenter_abm.policy import EnergyAwareMigrationPolicy
from datacenter_abm.power import PowerModel


class PolicyTests(unittest.TestCase):
    def test_only_energy_positive_migration_is_applied(self) -> None:
        source = Server(0)
        target = Server(1)
        source.add(Service(1, 0.45, 0.45, 0.45))
        source.add(Service(2, 0.45, 0.45, 0.45))
        target.add(Service(3, 0.2, 0.2, 0.2))
        policy = EnergyAwareMigrationPolicy(
            PowerModel(idle_watts=0.0, standby_watts=0.0),
            overload_threshold=0.85,
            low_load_threshold=0.6,
            migration_cost_watts=0.0,
        )
        migrations = policy.propose([source, target])
        self.assertEqual(len(migrations), 1)
        self.assertGreater(migrations[0].predicted_saving_watts, 0)
        self.assertEqual(policy.apply([source, target], migrations), 1)

    def test_repository_contains_only_overloaded_agents(self) -> None:
        overloaded = Server(0)
        overloaded.add(Service(1, 0.95, 0.2, 0.2))
        normal = Server(1)
        normal.add(Service(2, 0.3, 0.3, 0.3))
        policy = EnergyAwareMigrationPolicy(overload_threshold=0.9)
        self.assertEqual(policy.overload_repository([overloaded, normal]), [0])


if __name__ == "__main__":
    unittest.main()
