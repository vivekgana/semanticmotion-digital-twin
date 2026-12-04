# Target architecture (not implemented)
Preserve semantic_motion/layer1/intent.py, layer2/trajectory.py, layer3/motor.py and pipeline.py as baseline. Existing Gradio app and CPU deployment remain simulation-only.
```mermaid
flowchart TD
 A[Agent or operator] --> B[SemanticShield policy gateway]
 B --> C[Layer 1 structured intent]
 C --> D[Layer 2 bounded trajectory]
 D --> E[Layer 3 adapter interface]
 E --> F[Existing simulation backend]
 E --> G[Local guarded execution service]
 G --> H[Independent safety controls and actuator]
 E --> I[SLayer telemetry]
 J[Catalog and configurator] --> K[SemanticPassport SKU evidence]
 K --> L[Merchant MCP quote service]
```
## Contracts
Layer 1: versioned task ID, capability, units, device profile and requested constraints; reject unknown operations. Layer 2: deterministic bounds, timestamps, velocity/acceleration and workspace checks; no claim of collision safety from existing simulator. Layer 3: discover capabilities, read status, validate, execute locally, stop, close; simulation default. Physical adapter requires local enable and independent safety review. Device profiles include joint limits, units, firmware revision, transport and calibration. Use ROS 2/ros2_control, MoveIt 2 and Nav2 only in later adapters.
Telemetry: version, device ID, task ID, UTC timestamp, monotonic sequence, units, measured state, fault and policy outcome; no secrets. SLayer ingests events asynchronously; telemetry loss cannot bypass safety. Forge supplies proposed plans, never direct actuator commands. Passport provides versioned component evidence, not certification. Merchant and robot identities, credentials and networks remain separate.
## Deployment
Public HF Space: existing simulation/catalog only. Local bench service: separate dependencies and process, no public ingress. CI uses mocks; physical testing manual. Do not change workflow, Dockerfile, requirements or app in planning PR.
