# Phased prototype BOM (USD planning allowances)
Not a purchasing authorization or validated electrical design. Reuse components; obtain quotes and confirm exact voltage, current, connector, protocol and mechanical ratings before ordering.
| Phase | Component | Qty | Allowance |
|---|---|---:|---:|
| A | Smart servo with feedback | 1 | 65 |
| A | Controller and compatible bus interface | 1 | 35 |
| A | Rated protected supply | 1 | 45 |
| A | Independent power interruption, fuse and enclosure | 1 set | 75 |
| A | Guarded fixture, cables and fasteners | 1 set | 60 |
| | A subtotal | | 280 |
| B | Compatible six-axis arm kit and remaining actuators | 1 | 350 |
| B | Gripper, mounts and wiring | 1 set | 100 |
| B | Supply/protection upgrade | 1 set | 100 |
| | B incremental | | 550 |
| C | Mobile chassis, motors, encoders | 1 | 300 |
| C | Motor controller and protected battery/charger | 1 set | 180 |
| C | Mounts, protection and wiring | 1 set | 120 |
| | C incremental | | 600 |
| D | Edge compute | 1 | 350 |
| D | Camera and range sensing | 1 set | 300 |
| D | Integration mounts, spares and protection | 1 set | 220 |
| | D incremental | | 870 |
| | Total hardware ceiling | | 2300 |
Remaining Motion annual allocation $700 for shipping, test consumables, support and contingency; release in phases only after funding and acceptance. Candidate suppliers: ROBOTIS, Seeed, Waveshare, Pololu, DigiKey, Mouser; no reseller authorization assumed. Compare PRs #4 and #5 before selecting servo family or ordering; do not mix incompatible bus voltages or protocols. Phase A gate: qualified review of power path and guarding, independent stop and manual reset, no-load bounded tests, feedback and fault evidence. Phase B gate: mechanical load and workspace review. Phase C gate: navigation and stopping review. Phase D gate: combined stability, payload and risk assessment. No industrial certification claimed.
