from __future__ import annotations

import argparse
import csv
from pathlib import Path

from datacenter_abm.reported import aggregate_reductions, audit_reported_tables


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", type=Path, default=Path("data"))
    parser.add_argument("--output", type=Path, default=Path("results"))
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)

    audits = audit_reported_tables(args.data)
    aggregate = aggregate_reductions(audits)
    summary_path = args.output / "recomputed-reductions.csv"
    with summary_path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(["experiment", "before_sum", "after_sum", "reduction_percent"])
        for audit in audits:
            writer.writerow(
                [audit.experiment, audit.before_sum, audit.after_sum, audit.reduction_percent]
            )
        writer.writerow(
            ["macro", "", "", aggregate["macro_group_reduction_percent"]]
        )
        writer.writerow(
            ["pooled", "", "", aggregate["pooled_observation_reduction_percent"]]
        )

    try:
        import matplotlib.pyplot as plt
    except ImportError as error:
        raise SystemExit("Install plotting support with: pip install -e '.[viz]'") from error

    thesis = [19.43, 12.71, 17.09]
    recomputed = [audit.reduction_percent for audit in audits]
    labels = ["Server count", "Applications", "Interval"]
    positions = list(range(len(labels)))
    width = 0.36
    fig, axis = plt.subplots(figsize=(8.4, 4.8))
    axis.bar([position - width / 2 for position in positions], thesis, width, label="Thesis stated", color="#94A3B8")
    axis.bar([position + width / 2 for position in positions], recomputed, width, label="Recomputed", color="#0F766E")
    axis.axhline(16.41, color="#D97706", linestyle="--", linewidth=1.4, label="Thesis average: 16.41%")
    axis.axhline(aggregate["macro_group_reduction_percent"], color="#115E59", linestyle=":", linewidth=1.8, label="Recomputed macro: 15.24%")
    axis.set_ylabel("Power reduction (%)")
    axis.set_xticks(positions, labels)
    axis.set_ylim(0, 22)
    axis.set_title("Thesis-stated vs table-recomputed reductions")
    axis.grid(axis="y", alpha=0.22)
    axis.legend(frameon=False, ncols=2)
    fig.tight_layout()
    fig.savefig(args.output / "recomputed-reductions.png", dpi=180)


if __name__ == "__main__":
    main()
