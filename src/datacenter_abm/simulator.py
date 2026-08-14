from __future__ import annotations

import random
from dataclasses import dataclass

from datacenter_abm.models import Server, Service
from datacenter_abm.policy import EnergyAwareMigrationPolicy
from datacenter_abm.power import PowerModel


@dataclass(frozen=True)
class SimulationConfig:
    num_servers: int = 48
    num_services: int = 400
    steps: int = 100
    seed: int = 0
    overload_threshold: float = 0.9
    low_load_threshold: float = 0.6
    migration_cost_wh: float = 0.02
    step_minutes: float = 1.0

    def __post_init__(self) -> None:
        if min(self.num_servers, self.num_services, self.steps) <= 0:
            raise ValueError("servers, services and steps must be positive")


@dataclass(frozen=True)
class SimulationResult:
    energy_kwh: float
    migrations: int
    unplaced_services: int
    peak_utilization: float


def _make_services(count: int, rng: random.Random) -> list[Service]:
    return [
        Service(
            service_id=index,
            cpu=rng.uniform(0.040, 0.120),
            memory=rng.uniform(0.030, 0.100),
            network=rng.uniform(0.020, 0.080),
        )
        for index in range(count)
    ]


def _seeded_fit(
    servers: list[Server], services: list[Service], rng: random.Random
) -> int:
    unplaced = 0
    for service in services:
        candidates = [server for server in servers if server.can_host(service)]
        if not candidates:
            unplaced += 1
            continue
        # The original arrival process is unavailable. Seeded feasible placement
        # preserves repeatability while creating heterogeneous agent loads.
        target = rng.choice(candidates)
        target.add(service)
    return unplaced


def simulate(config: SimulationConfig, use_migration: bool) -> SimulationResult:
    rng = random.Random(config.seed)
    servers = [Server(server_id=index) for index in range(config.num_servers)]
    services = _make_services(config.num_services, rng)
    rng.shuffle(services)
    unplaced = _seeded_fit(servers, services, rng)
    power_model = PowerModel()
    step_hours = config.step_minutes / 60.0
    migration_cost_watts = config.migration_cost_wh / step_hours
    policy = EnergyAwareMigrationPolicy(
        power_model=power_model,
        overload_threshold=config.overload_threshold,
        low_load_threshold=config.low_load_threshold,
        migration_cost_watts=migration_cost_watts,
    )
    total_wh = 0.0
    migrations = 0
    peak = 0.0
    for _ in range(config.steps):
        if use_migration:
            migrations += policy.apply(servers, policy.propose(servers))
        peak = max(peak, *(server.peak_utilization() for server in servers))
        total_wh += sum(power_model.server_watts(server) for server in servers) * step_hours
    return SimulationResult(
        energy_kwh=total_wh / 1000.0,
        migrations=migrations,
        unplaced_services=unplaced,
        peak_utilization=peak,
    )
