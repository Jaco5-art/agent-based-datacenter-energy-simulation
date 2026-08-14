# Reconstruction notes

## What was available

Only the final 56-page thesis PDF was available. It contains:

- a description of the coordinator-mediated migration strategy;
- a partial NetLogo code screenshot;
- the experiment configuration;
- three ten-run power-consumption tables;
- boxplots and a written results discussion.

No `.nlogo` model, Python analysis scripts, raw event traces, dependency lockfile or version-control history was retained.

## What was reconstructed

The Python package implements the behaviour that can be supported by the report:

1. server and service agents with CPU, memory and network demand;
2. overload publication to a coordinator repository;
3. low-load candidate discovery;
4. two-server power comparison before and after a proposed migration;
5. migration only when predicted savings exceed overhead;
6. deterministic seeded simulation and CLI output;
7. table transcription and independent result aggregation.

## What was not reconstructed

The report does not define enough detail to reproduce:

- the supervisor's base cloud simulator;
- the full NetLogo event schedule;
- exact service arrival and lifetime processes;
- the trained simple-linear-regression power estimator;
- SLA penalties and all consolidation behaviours;
- the precise aggregation used to obtain the stated 16.41% reduction.

The code therefore uses a documented normalized workload and a configurable convex power curve. It is a reference implementation, not a claim of source recovery.
