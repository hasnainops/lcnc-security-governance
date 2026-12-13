const test = require("node:test");
const assert = require("node:assert/strict");
const { parseFields, validateCredential } = require("../governance-portal/owner-context.js");
const { classificationPrimary } = require("../governance-portal/classification-primary.js");

test("field descriptions preserve schema and reject inconsistent definitions", () => {
  assert.deepEqual(parseFields("request_id: Purchase request ID\namount: Purchase amount", "declared_schema"), [
    { name: "request_id", description: "Purchase request ID" }, { name: "amount", description: "Purchase amount" }
  ]);
  assert.throws(() => parseFields("amount: One\nAmount: Two", "declared_schema"));
  assert.throws(() => parseFields("password=actual-value", "declared_schema"));
  assert.throws(() => parseFields("", "declared_schema"));
  assert.deepEqual(parseFields("", "no_data_fields"), []);
});

test("credential validation binds the selected application and expiry", () => {
  const credential = { application_id: "app-1", token: "lo1_" + "t".repeat(43), expires_at: new Date(Date.now() + 60000).toISOString() };
  assert.equal(validateCredential(credential, "app-1"), credential);
  assert.throws(() => validateCredential(credential, "app-2"));
  assert.throws(() => validateCredential({ ...credential, expires_at: "2000-01-01" }, "app-1"));
  assert.throws(() => validateCredential({ ...credential, token: "invalid" }, "app-1"));
});

test("the governance summary withholds a stored suggestion when evidence is stale", () => {
  assert.equal(classificationPrimary({
    ml_classification_status: "assessed",
    suggested_classification: "internal",
    confidence: .8
  }), "internal");
  assert.equal(classificationPrimary({
    ml_classification_status: "stale",
    suggested_classification: "public"
  }), "stale");
  assert.equal(classificationPrimary(null), "Current evidence unavailable");
});
