import test from "node:test";
import assert from "node:assert/strict";
import {
  ALLOWED_READ_TOOLS, assertAllowedTool, filterAllowedTools
} from "../src/policy.mjs";

test("only read-only merchant tools are exposed", () => {
  const upstream = [
    { name: "payment_get" }, { name: "refunds_get" },
    { name: "balances_get" }, { name: "refunds_create" },
  ];
  assert.deepEqual(
    filterAllowedTools(upstream).map((tool) => tool.name),
    [...ALLOWED_READ_TOOLS]
  );
});

test("refund creation and unknown tools are denied", () => {
  assert.throws(() => assertAllowedTool("refunds_create"), /not permitted/);
  assert.throws(() => assertAllowedTool("payment_create"), /not permitted/);
});

test("read-only tools are allowed", () => {
  for (const name of ALLOWED_READ_TOOLS) assert.doesNotThrow(() => assertAllowedTool(name));
});
