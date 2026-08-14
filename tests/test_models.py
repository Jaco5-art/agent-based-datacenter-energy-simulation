import unittest

from datacenter_abm.models import Server, Service


class ModelTests(unittest.TestCase):
    def test_capacity_is_enforced(self) -> None:
        server = Server(0)
        server.add(Service(1, 0.7, 0.4, 0.3))
        self.assertFalse(server.can_host(Service(2, 0.4, 0.1, 0.1)))

    def test_remove_returns_same_service(self) -> None:
        server = Server(0)
        service = Service(7, 0.1, 0.2, 0.3)
        server.add(service)
        self.assertEqual(server.remove(7), service)
        self.assertFalse(server.services)


if __name__ == "__main__":
    unittest.main()
