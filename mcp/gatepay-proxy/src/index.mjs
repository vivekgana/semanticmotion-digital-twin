#!/usr/bin/env node
import { Client } from "@modelcontextprotocol/sdk/client/index.js";
import { StdioClientTransport } from "@modelcontextprotocol/sdk/client/stdio.js";
import { Server } from "@modelcontextprotocol/sdk/server/index.js";
import { StdioServerTransport } from "@modelcontextprotocol/sdk/server/stdio.js";
import { CallToolRequestSchema, ListToolsRequestSchema } from "@modelcontextprotocol/sdk/types.js";
import { assertAllowedTool, filterAllowedTools } from "./policy.mjs";

const REQUIRED_ENV = ["GATEPAY_CLIENT_ID", "GATEPAY_SECRET_KEY", "GATEPAY_RESTRICTED_KEY"];
for (const name of REQUIRED_ENV) {
  if (!process.env[name]) throw new Error("Missing required environment variable: " + name);
}

// Pass only process-launch essentials and GatePay credentials to the upstream.
const passthroughNames = [
  "PATH", "HOME", "USERPROFILE", "APPDATA", "LOCALAPPDATA",
  "SystemRoot", "ComSpec", "TEMP", "TMP",
  ...REQUIRED_ENV, "GATEPAY_BASE_URL",
];
const childEnv = Object.fromEntries(
  passthroughNames
    .filter((name) => process.env[name] !== undefined)
    .map((name) => [name, process.env[name]])
);

const upstreamTransport = new StdioClientTransport({
  command: "npx",
  args: ["--yes", "gatepay-merchant-mcp@1.0.0"],
  env: childEnv,
});
const upstream = new Client(
  { name: "semanticmotion-gatepay-upstream", version: "0.1.0" },
  { capabilities: {} }
);
await upstream.connect(upstreamTransport);

const upstreamTools = await upstream.listTools();
const visibleTools = filterAllowedTools(upstreamTools.tools ?? []);
const visibleNames = new Set(visibleTools.map((tool) => tool.name));
for (const required of ["payment_get", "refunds_get", "balances_get"]) {
  if (!visibleNames.has(required)) {
    throw new Error("Expected read-only GatePay tool is missing upstream: " + required);
  }
}

const server = new Server(
  { name: "semanticmotion-gatepay-readonly", version: "0.1.0" },
  { capabilities: { tools: {} } }
);

server.setRequestHandler(ListToolsRequestSchema, async () => ({ tools: visibleTools }));
server.setRequestHandler(CallToolRequestSchema, async (request) => {
  const { name, arguments: args } = request.params;
  assertAllowedTool(name);
  if (args !== undefined && (args === null || typeof args !== "object" || Array.isArray(args))) {
    throw new Error("GatePay tool arguments must be an object.");
  }

  // Do not log merchant identifiers, arguments, credentials, or payment payloads.
  const requestId = Date.now().toString(36) + "-" + Math.random().toString(16).slice(2, 10);
  try {
    const result = await upstream.callTool({ name, arguments: args ?? {} });
    process.stderr.write(JSON.stringify({
      event: "gatepay_tool_call", requestId, name, outcome: "completed"
    }) + "\n");
    return result;
  } catch (error) {
    process.stderr.write(JSON.stringify({
      event: "gatepay_tool_call", requestId, name, outcome: "failed"
    }) + "\n");
    throw error;
  }
});

// Local stdio only: this process does not open an unauthenticated HTTP listener.
await server.connect(new StdioServerTransport());
