# SemanticMotion and GatePay MCP integration

## SemanticMotion MCP server

Install mcp-server-requirements.txt in a trusted local environment, then start the server with:

python -m semantic_motion.mcp_server

The server uses MCP stdio transport. It exposes only:

- preview_joint_motion: calls the existing deterministic simulation and returns the simulated trajectory.
- get_hardware_status: reads local status; it cannot arm or move a robot.

There is intentionally no physical motion, enable, calibration-write, or E-stop-reset tool. Do not expose this stdio process directly on a public network. For remote MCP access, put it behind an authenticated gateway with TLS, per-user authorization, audit logs, and network policy. Do not use a public Hugging Face Space as the actuator gateway.

## GatePay Merchant MCP

GatePay is a separate commerce sidecar, not part of the motion-control chain. The upstream GatePay Merchant MCP repository currently documents these tools:

- \`payment_get\`: query order details by \`prepay_id\` or \`merchant_trade_no\`.
- \`refunds_get\`: query refund details by \`refund_request_id\`.
- \`balances_get\`: query merchant balances, optionally filtered by currency.
- \`refunds_create\`: initiate a full or partial refund.

The published tool list does not document payment or checkout creation. Do not invent or call an undocumented checkout tool.

**Security requirement:** the upstream server exposes \`refunds_create\`, which has a financial side effect. Do not attach the upstream GatePay server directly to a general-purpose AI agent. First configure an MCP host or policy gateway that explicitly allowlists only \`payment_get\`, \`refunds_get\`, and \`balances_get\`, and blocks \`refunds_create\`. If your MCP host cannot enforce that per-tool allowlist, run GatePay in a separate operator-only MCP client/session and do not connect it to an autonomous agent. A restricted key is not assumed to be read-only; verify its effective permissions with GatePay.

Example for a dedicated, restricted **operator-only** MCP client after the allowlist/policy control is in place:

\`\`\`json
{
  "mcpServers": {
    "gatepay-merchant": {
      "command": "npx",
      "args": ["-y", "gatepay-merchant-mcp@latest"],
      "env": {
        "GATEPAY_CLIENT_ID": "INJECT_FROM_SECRET_STORE",
        "GATEPAY_SECRET_KEY": "INJECT_FROM_SECRET_STORE",
        "GATEPAY_RESTRICTED_KEY": "INJECT_FROM_SECRET_STORE"
      }
    }
  }
}
\`\`\`

Inject the actual values only through the MCP host's protected secret store. Never commit live credentials, paste secrets into source code or chat, or include them in GitHub Actions logs or Hugging Face Space variables.

Payment state may support a paid-order check, product reservation, or resale ledger update after reconciliation. It must never enable a motor, release an E-stop, change a joint limit, or bypass human motion approval.

Upstream project: https://github.com/gate/gatepay-merchant-mcp
