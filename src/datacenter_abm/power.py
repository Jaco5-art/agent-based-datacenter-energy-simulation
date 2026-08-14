from __future__ import annotations

from dataclasses import dataclass

from datacenter_abm.models import Server, Service


@dataclass(frozen=True)
class PowerModel:
    """Configurable server power estimator.

    The exponent permits a convex utilization-to-power curve. This is an
    independent reconstruction, not the unavailable original NetLogo model.
    """

    idle_watts: float = 45.0
    max_watts: float = 180.0
    exponent: float = 2.0
    standby_watts: float = 4.0

    def watts_for_utilization(self, utilization: float, active: bool = True) -> float:
        if not active:
            return self.standby_watts
        bounded = min(max(float(utilization), 0.0), 1.0)
        return self.idle_watts + (self.max_watts - self.idle_watts) * bounded**self.exponent

    def server_watts(self, server: Server) -> float:
        return self.watts_for_utilization(
            server.peak_utilization(), active=bool(server.services)
        )

    def projected_watts(self, server: Server, service: Service, add: bool) -> float:
        cpu, memory, network = server.load()
        sign = 1.0 if add else -1.0
        projected = max(
            (cpu + sign * service.cpu) / server.capacity_cpu,
            (memory + sign * service.memory) / server.capacity_memory,
            (network + sign * service.network) / server.capacity_network,
        )
        remaining = len(server.services) + (1 if add else -1)
        return self.watts_for_utilization(projected, active=remaining > 0)
