# v0.2 Hardware Foundation implementation plan
Planning only. Do not merge PRs #3/#4/#5 automatically. Review overlap, dependencies and CI; choose one hardware path before coding.
## January four-week sequence
1. Baseline: inspect current main, run python -m compileall semantic_motion app.py and python -m pytest; record CPU Space runtime and /config evidence; compare #3 against merged #2.
2. Adapter: propose typed capability/profile and lifecycle interfaces, simulation wrapper and mock transport; preserve existing public API and default behavior.
3. Security: policy and approval contract, audit schema, telemetry and negative tests; no public physical execution. Review single-joint BOM and safety design.
4. Commercial: quote-only catalog compatibility proof, 20 prospects and two proposals; review funding and acceptance before hardware purchase.
## Proposed implementation locations
semantic_motion/layer3/adapters/{base,simulation,serial_joint}.py; semantic_motion/security/{policy,audit}.py; configs/device_profiles/; hardware/single_joint/; firmware/; tests/test_adapters.py and tests/test_policy.py. Names subject to existing PR reconciliation.
## Release gates
Existing regression suite and new mock tests pass; default simulation works without serial/ROS dependencies; no public hardware routes; documented local enable, independent stop, manual reset and bench evidence before claiming hardware readiness. No deployment changes in this PR. Separate implementation PRs, review and rollback plan; revert implementation if regressions. Hardware remains disabled until qualified review. GatePay integration deferred pending verified interface.
