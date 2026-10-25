const test = require("node:test");
const assert = require("node:assert");

test("contractors router exports a router", () => {
  const router = require("../src/routes/contractors");
  assert.ok(router.stack.length > 0);
});
