# SemanticMotion and GatePay MCP integration

## SemanticMotion MCP server

Install mcp-server-requirements.txt in a trusted local environment, then start the server with:

python -m semantic_motion.mcp_server

The server uses MCP stdio transport. It exposes only:

- preview_joint_motion: calls the existing deterministic simulation and returns the simulated trajectory.
- get_hardware_status: reads local status; it cannot arm or move a robot.

There is intentionally no physical motion, enable, calibration-write, or E-stop-reset tool. Do not expose this stdio process directly on a public network. For remote MCP access, put it behind an authenticated gateway with TLS, per-user authorization, audit logs, and network policy. Do not use a public Hugging Face Space as the actuator gateway.

## GatePay Merchant MCP

GatePay is a separate commerce sidecar, not part of the motion-control chain. The upstream GatePay Merchant MCP repository documents these tools: payment_get, refunds_get, balances_get, and refunds_create. The published README documents payment/order lookup and refunds, not a payment/checkout creation tool. Do not build a checkout flow against an undocumented tool.

Start with payment_get, refunds_get, and balances_get for business reconciliation. refunds_create is a financial side-effect and must not be exposed to general-purpose agents in this initial integration. Enforce the tool allowlist in the MCP host or a policy gateway; if the host cannot enforce per-tool access, do not connect the merchant server to that agent. Use a merchant restricted key with only the permissions needed, where GatePay supports them, and verify the actual permission model with the merchant account owner.

The example configuration is a template only. Inject GATEPAY_CLIENT_ID, GATEPAY_SECRET_KEY, and GATEPAY_RESTRICTED_KEY from the MCP host's secret manager or protected environment. Never commit live credentials. Do not paste secrets into chat, source code, JSON committed to Git, GitHub Actions logs, or Hugging Face Space variables.

Payment state may support a paid-order check, product reservation, or resale ledger update after reconciliation. A paid order must never enable a motor, release an E-stop, change a joint limit, or bypass human motion approval.

Upstream project: https://github.com/gate/gatepay-merchant-mcp
