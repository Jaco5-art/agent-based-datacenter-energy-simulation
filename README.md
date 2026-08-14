# Agent-Based Datacenter Energy Simulation

[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-3776AB)](https://www.python.org/)
[![CI](https://img.shields.io/badge/CI-8%20tests-16A34A)](#verification)
[![License: MIT](https://img.shields.io/badge/license-MIT-0F172A)](LICENSE)
[![Provenance](https://img.shields.io/badge/code-clean--room%20reconstruction-D97706)](#provenance-and-scope)

A transparent Python reconstruction and reproducibility audit of a 2024 final-year project on agent-based datacenter energy management. Server agents publish overload state to a coordinator, which evaluates service migrations and accepts a move only when the predicted two-server power reduction exceeds its migration cost.

**中文简介：**本项目源于2024年本科毕业设计，在既有NetLogo云数据中心模拟器上设计基于公共协调Agent的服务迁移策略。由于原始工程文件未保留，本仓库明确区分论文原始证据与当前Python重构实现，并对论文表格进行可复核的数据审计，不将未复现的结果包装为已验证结论。

> **Important result note:** the thesis reports an average power reduction of **16.41%**. A direct recomputation from the three tables embedded in the report yields a **15.24% macro average across experiment groups** and a **15.18% pooled reduction**. The repository preserves both values and does not present the thesis number as independently reproduced.

![Coordinator-mediated migration](docs/assets/agent-collaboration.png)

## Project contribution

The original academic work extended an existing NetLogo cloud simulator developed by the project supervisor. The student contribution described in the thesis was:

- representing each physical server as an autonomous agent and workloads as services;
- adding a public coordinator that collects overload state;
- designing a service-migration decision based on source and destination power differences;
- evaluating the updated and previous simulators under controlled server-count, application-count and simulation-interval settings;
- running each condition ten times and analysing power-consumption distributions.

The public repository adds a clean-room Python implementation, automated tests, a command-line interface, machine-readable transcriptions of the reported tables and a reproducibility audit.

## System design

```mermaid
flowchart LR
    A[Server agents] -->|publish overload state| B[Coordinator repository]
    C[Low-load agents] -->|query capacity| B
    B --> D[Candidate migration]
    D --> E{Power saved > migration cost?}
    E -->|yes| F[Migrate service]
    E -->|no| G[Keep placement]
    F --> H[Update load and energy]
    G --> H
```

For a candidate service, the policy compares:

```text
before = P(source) + P(target)
after  = P(source without service) + P(target with service) + migration cost
accept when before > after
```

The reconstructed implementation uses normalized CPU, memory and network capacities and a configurable utilization-to-power curve. It is intentionally small enough to inspect and test.

## Reported experiment design

| Experiment group | Controlled values | Fixed values | Repetitions |
| --- | --- | --- | ---: |
| Server count | 48, 72, 96, 120 | 400 services, interval 400 | 10 |
| Application count | 400, 350, 300, 250 | 48 servers, interval 400 | 10 |
| Simulation interval | 400, 350, 300, 250 | 48 servers, 400 services | 10 |

The thesis also lists rack space 8, six racks, random seed 0, resource-usage distributions `[2, 4]`, utilization thresholds `[20, 90]`, automatic migration enabled and a stepwise simple-linear-regression power model.

## Reproducibility audit

The three report tables were transcribed into [`data/`](data/) and recomputed without modifying observations.

| Group | Thesis-stated reduction | Recomputed from table sums |
| --- | ---: | ---: |
| Server count | 19.43% | 13.90% |
| Application count | 12.71% | 14.82% |
| Interval | 17.09% | 16.99% |
| Macro average | **16.41%** | **15.24%** |

The pooled reduction across all transcribed observations is **15.18%**. Possible causes include an undocumented aggregation rule, transcription in the original report, or a calculation error. The original NetLogo project files are unavailable, so the discrepancy cannot be resolved retrospectively. See [result audit](docs/result-audit.md).

![Recomputed reductions](results/recomputed-reductions.png)

## Quick start

```bash
python -m pip install -e .
```

Audit the reported tables:

```bash
datacenter-abm audit --data data
```

Run the reconstructed simulator without and with migration:

```bash
datacenter-abm simulate --servers 48 --services 400 --steps 100 --seed 0
datacenter-abm simulate --servers 48 --services 400 --steps 100 --seed 0 --migration
```

The Python simulator is a behavioural reference implementation. Its output must not be compared directly with the thesis kWh values because the original simulator's complete event logic, calibration data and NetLogo source were not retained.

## Repository structure

```text
.
├── configs/                 # Example simulation parameters
├── data/                    # Ten-run tables transcribed from the thesis
├── docs/                    # Sanitized thesis, figures and audit notes
├── results/                 # Recomputed summary and chart
├── scripts/                 # Deterministic report-analysis script
├── src/datacenter_abm/      # Agents, power model, policy, simulator and CLI
└── tests/                   # Unit and reproducibility tests
```

## Verification

```bash
python -m unittest discover -s tests -v
python -m compileall -q src scripts tests
```

GitHub Actions runs the same checks on Python 3.10 and 3.12.

## Provenance and scope

- The original thesis is provided as a [sanitized PDF](docs/original-thesis-sanitized.pdf); the student identifier was removed before publication.
- The extracted diagrams and boxplots come from that thesis.
- The original NetLogo simulator was developed by the project supervisor and is not redistributed.
- The original extension source was not retained. Everything under `src/` is a clean-room reconstruction based on the written method and visible code excerpt.
- The reconstruction does not claim numerical equivalence to the original simulator.
- The thesis-reported **16.41%** is historical evidence, not a newly reproduced benchmark.

## Limitations

- No original `.nlogo` model, event trace or simulator calibration files are available.
- The report tables contain caption inconsistencies and do not reproduce the stated group percentages under direct aggregation.
- The Python model simplifies arrival processes, service lifetimes, SLA penalties, heterogeneous racks and the original power estimator.
- Results from the reconstructed simulator are useful for software validation and policy exploration, not as evidence for production datacenter savings.

## License

The clean-room Python reconstruction is released under the [MIT License](LICENSE). The thesis and extracted thesis figures remain academic project materials and are included for documentation and audit.
