export const ALLOWED_READ_TOOLS = Object.freeze([
  "payment_get",
  "refunds_get",
  "balances_get",
]);

export function filterAllowedTools(tools) {
  return tools.filter((tool) => ALLOWED_READ_TOOLS.includes(tool.name));
}

export function assertAllowedTool(name) {
  if (!ALLOWED_READ_TOOLS.includes(name)) {
    throw new Error("GatePay tool is not permitted by SemanticMotion policy: " + name);
  }
}
