from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class GroupAudit:
    experiment: str
    before_sum: float
    after_sum: float
    reduction_percent: float


def _read_wide_table(path: Path) -> tuple[float, float]:
    before = 0.0
    after = 0.0
    with path.open(newline="", encoding="utf-8") as stream:
        reader = csv.DictReader(stream)
        if not reader.fieldnames:
            raise ValueError(f"Empty table: {path}")
        for row in reader:
            for column, value in row.items():
                if column in {None, "run"} or value in {None, ""}:
                    continue
                if column.endswith("_before"):
                    before += float(value)
                elif column.endswith("_after"):
                    after += float(value)
    if before <= 0:
        raise ValueError(f"No before-strategy observations in {path}")
    return before, after


def audit_reported_tables(data_directory: str | Path) -> list[GroupAudit]:
    directory = Path(data_directory)
    audits: list[GroupAudit] = []
    for experiment in ("server", "application", "interval"):
        before, after = _read_wide_table(directory / f"reported_{experiment}_runs.csv")
        audits.append(
            GroupAudit(
                experiment=experiment,
                before_sum=before,
                after_sum=after,
                reduction_percent=(before - after) / before * 100.0,
            )
        )
    return audits


def aggregate_reductions(audits: list[GroupAudit]) -> dict[str, float]:
    if not audits:
        raise ValueError("At least one audit group is required")
    macro = sum(audit.reduction_percent for audit in audits) / len(audits)
    before = sum(audit.before_sum for audit in audits)
    after = sum(audit.after_sum for audit in audits)
    return {
        "macro_group_reduction_percent": macro,
        "pooled_observation_reduction_percent": (before - after) / before * 100.0,
    }
