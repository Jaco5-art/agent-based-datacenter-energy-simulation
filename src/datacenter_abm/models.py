from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Service:
    """A normalized service workload assigned to one server agent."""

    service_id: int
    cpu: float
    memory: float
    network: float

    def __post_init__(self) -> None:
        for name, value in (
            ("cpu", self.cpu),
            ("memory", self.memory),
            ("network", self.network),
        ):
            if value < 0:
                raise ValueError(f"{name} demand must be non-negative")


@dataclass
class Server:
    """A server agent with normalized CPU, memory and network capacities."""

    server_id: int
    capacity_cpu: float = 1.0
    capacity_memory: float = 1.0
    capacity_network: float = 1.0
    services: dict[int, Service] = field(default_factory=dict)

    def load(self) -> tuple[float, float, float]:
        return (
            sum(service.cpu for service in self.services.values()),
            sum(service.memory for service in self.services.values()),
            sum(service.network for service in self.services.values()),
        )

    def utilization(self) -> tuple[float, float, float]:
        cpu, memory, network = self.load()
        return (
            cpu / self.capacity_cpu,
            memory / self.capacity_memory,
            network / self.capacity_network,
        )

    def peak_utilization(self) -> float:
        return max(self.utilization(), default=0.0)

    def can_host(self, service: Service) -> bool:
        cpu, memory, network = self.load()
        return (
            cpu + service.cpu <= self.capacity_cpu + 1e-12
            and memory + service.memory <= self.capacity_memory + 1e-12
            and network + service.network <= self.capacity_network + 1e-12
        )

    def add(self, service: Service) -> None:
        if service.service_id in self.services:
            raise ValueError(f"Service {service.service_id} is already assigned")
        if not self.can_host(service):
            raise ValueError(f"Server {self.server_id} lacks capacity")
        self.services[service.service_id] = service

    def remove(self, service_id: int) -> Service:
        try:
            return self.services.pop(service_id)
        except KeyError as error:
            raise ValueError(f"Service {service_id} is not on server {self.server_id}") from error
