from __future__ import annotations

import argparse
import json
from dataclasses import asdict
from pathlib import Path

from datacenter_abm.reported import aggregate_reductions, audit_reported_tables
from datacenter_abm.simulator import SimulationConfig, simulate


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Agent-based datacenter energy tools")
    subparsers = parser.add_subparsers(dest="command", required=True)

    audit = subparsers.add_parser("audit", help="Recompute reductions from thesis tables")
    audit.add_argument("--data", type=Path, default=Path("data"))

    run = subparsers.add_parser("simulate", help="Run the reconstructed Python simulator")
    run.add_argument("--servers", type=int, default=48)
    run.add_argument("--services", type=int, default=400)
    run.add_argument("--steps", type=int, default=100)
    run.add_argument("--seed", type=int, default=0)
    run.add_argument("--migration", action="store_true")
    return parser


def main() -> None:
    args = build_parser().parse_args()
    if args.command == "audit":
        audits = audit_reported_tables(args.data)
        output = {
            "groups": [asdict(audit) for audit in audits],
            **aggregate_reductions(audits),
            "thesis_reported_average_percent": 16.41,
        }
    else:
        config = SimulationConfig(
            num_servers=args.servers,
            num_services=args.services,
            steps=args.steps,
            seed=args.seed,
        )
        output = asdict(simulate(config, use_migration=args.migration))
    print(json.dumps(output, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
