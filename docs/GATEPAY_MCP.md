# GatePay Merchant MCP integration

SemanticMotion uses the upstream gatepay-merchant-mcp server behind a local
stdio policy proxy. The proxy is a commerce integration; it has no actuator,
robot-motion, or firmware authority.

## What the upstream currently supports

The upstream GatePay Merchant MCP README documents:

- payment_get: query an order by prepay_id or merchant_trade_no
- refunds_get: query a refund by refund_request_id
- balances_get: query merchant balances, optionally filtered by currency
- refunds_create: create full or partial refunds

The currently documented tool list does not include a customer payment/checkout
creation tool. This integration therefore supports payment/order status lookup
and merchant reconciliation; it does not initiate a new customer charge or buy
robot parts.

Upstream: https://github.com/gate/gatepay-merchant-mcp

## SemanticMotion policy

The mcp/gatepay-proxy directory launches the upstream server as a child process
and exposes only the first three read-only tools. refunds_create and any future
unrecognized tools are filtered from tools/list and rejected by tools/call. A
refund workflow needs separate business approval, an audit trail, amount and
recipient constraints, and a dedicated security review before it is enabled.

The proxy is local stdio only. It does not open a TCP/HTTP listener, and it must
not be deployed to the public Hugging Face Space. For remote MCP access, use an
authenticated private gateway with TLS, user authorization, network ACLs and
audit logging; that deployment is intentionally out of scope.

## Setup

Requirements: Node.js 18+ and npm.

~~~bash
cd mcp/gatepay-proxy
npm install
npm test
~~~

Configure your local MCP host to launch:
node /absolute/path/to/semanticmotion-digital-twin/mcp/gatepay-proxy/src/index.mjs

Supply these environment variables through the host's secret manager:
- GATEPAY_CLIENT_ID
- GATEPAY_SECRET_KEY
- GATEPAY_RESTRICTED_KEY
- optional GATEPAY_BASE_URL

The proxy pins the upstream CLI package to gatepay-merchant-mcp@1.0.0 and
passes only process-launch variables and GatePay variables to that child.
Do not put credentials in JSON config files, source control, Space variables,
logs, issue comments or screenshots. Prefer OS/environment secret storage.
Rotate any credential that has been pasted into a repository or chat.

## Test/deployment boundary

- Unit tests validate the tool allowlist without making GatePay API calls.
- Live integration tests require a GatePay test merchant account and are not
  run in normal CI.
- The proxy is separate from the Gradio Space and separate from embedded
  firmware. A successful payment lookup never authorizes motor motion.
