from __future__ import annotations

from dataclasses import dataclass

from datacenter_abm.models import Server, Service
from datacenter_abm.power import PowerModel


@dataclass(frozen=True)
class Migration:
    service_id: int
    source_id: int
    target_id: int
    predicted_saving_watts: float


class EnergyAwareMigrationPolicy:
    """Coordinator-mediated overload migration described in the thesis.

    Overloaded agents publish state to a coordinator. Candidate target agents
    are evaluated using the two-server power difference, and a migration is
    accepted only when predicted savings exceed migration overhead.
    """

    def __init__(
        self,
        power_model: PowerModel | None = None,
        overload_threshold: float = 0.9,
        low_load_threshold: float = 0.6,
        migration_cost_watts: float = 1.2,
    ) -> None:
        if not 0 < low_load_threshold < overload_threshold <= 1:
            raise ValueError("Require 0 < low_load_threshold < overload_threshold <= 1")
        self.power_model = power_model or PowerModel()
        self.overload_threshold = float(overload_threshold)
        self.low_load_threshold = float(low_load_threshold)
        self.migration_cost_watts = float(migration_cost_watts)

    def overload_repository(self, servers: list[Server]) -> list[int]:
        return [
            server.server_id
            for server in servers
            if server.peak_utilization() >= self.overload_threshold and server.services
        ]

    def _saving(self, source: Server, target: Server, service: Service) -> float:
        before = self.power_model.server_watts(source) + self.power_model.server_watts(target)
        after = self.power_model.projected_watts(source, service, add=False)
        after += self.power_model.projected_watts(target, service, add=True)
        return before - after - self.migration_cost_watts

    def propose(self, servers: list[Server]) -> list[Migration]:
        by_id = {server.server_id: server for server in servers}
        proposals: list[Migration] = []
        reserved_services: set[int] = set()
        for source_id in self.overload_repository(servers):
            source = by_id[source_id]
            services = sorted(
                source.services.values(),
                key=lambda service: max(service.cpu, service.memory, service.network),
                reverse=True,
            )
            best: Migration | None = None
            for service in services:
                if service.service_id in reserved_services:
                    continue
                for target in servers:
                    if target.server_id == source_id:
                        continue
                    if target.peak_utilization() > self.low_load_threshold:
                        continue
                    if not target.can_host(service):
                        continue
                    saving = self._saving(source, target, service)
                    candidate = Migration(
                        service.service_id, source_id, target.server_id, saving
                    )
                    if saving > 0 and (best is None or saving > best.predicted_saving_watts):
                        best = candidate
            if best is not None:
                proposals.append(best)
                reserved_services.add(best.service_id)
        return proposals

    @staticmethod
    def apply(servers: list[Server], migrations: list[Migration]) -> int:
        by_id = {server.server_id: server for server in servers}
        applied = 0
        for migration in migrations:
            source = by_id[migration.source_id]
            target = by_id[migration.target_id]
            if migration.service_id not in source.services:
                continue
            service = source.services[migration.service_id]
            if not target.can_host(service):
                continue
            target.add(source.remove(migration.service_id))
            applied += 1
        return applied
