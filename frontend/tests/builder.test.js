import { test } from "node:test";
import assert from "node:assert/strict";
import { appendSymbol } from "../src/builder.js";

test("preserves repeated letters and applies editing symbols in order", () => {
  const input = ["H", "E", "L", "L", "O", "SPACE", "X", "DEL", "A"];
  assert.equal(input.reduce(appendSymbol, ""), "HELLO A");
});

test("ignores unstable predictions and deletion on empty text", () => {
  assert.equal(appendSymbol("", "DEL"), "");
  assert.equal(appendSymbol("A", "-"), "A");
});
