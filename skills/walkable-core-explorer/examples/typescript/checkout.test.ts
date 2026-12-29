import assert from "node:assert/strict";
import { test } from "node:test";
import { initial, makeUpdate } from "./checkout.ts";
import { noLostOrder, noMixUp, walkCheckout } from "./world.ts";

test("the walk finds the lost order in the buggy version", () => {
  const report = walkCheckout("buggy");
  assert.equal(report.rule, noLostOrder);
  assert.deepEqual(report.trace, ["open A", "confirm", "server accepts", "open B"]);
});

test("the fixed version keeps all rules in all states", () => {
  for (const deliversLateAnswers of [false, true]) {
    const report = walkCheckout("fixed", { deliversLateAnswers });
    assert.equal(report.rule, null, report.trace.join(", "));
    assert.ok(report.isComplete);
    assert.deepEqual(report.missedGoals, []);
  }
});

test("a late answer changes the screen of a different order when the runtime delivers it", () => {
  const report = walkCheckout("buggy", { deliversLateAnswers: true, only: noMixUp });
  assert.deepEqual(report.trace, ["open A", "confirm", "open B", "late answer: rejected"]);
});

// The trace of the walk as a usual test. It stays in the project after the fix.
test("a new order does not replace an order that the app sends", () => {
  const update = makeUpdate("fixed");
  let [state] = update(initial, { type: "open", order: "A" });
  [state] = update(state, { type: "confirm" });
  [state] = update(state, { type: "open", order: "B" });
  assert.equal(state.order, "A");
  assert.ok(state.isSending);
});
