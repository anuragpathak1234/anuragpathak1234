// Run with Node.js 18 or later. No npm packages are needed.
"use strict";
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const { unpack, shift, classify } = require("./web/knn.js");
const report = require("./results.json");
const page = fs.readFileSync(path.join(__dirname, "DigitLens.html"), "utf8");
const data = JSON.parse(page.match(/id="data">([^<]+)<\/script>/)[1]);
const train = data.train.map(unpack);
const test = data.test.map(unpack);

assert.equal(train.length, report.train);
assert.equal(test.length, report.test);
assert.equal(classify(Array(64).fill(0), train, true, data.k), null);
for (const [key, result] of Object.entries(report.runs)) {
  const [mode, offset] = key.split("_");
  const errors = new Map(result.mistakes.map(m => [m.test_index, m.guess]));
  test.forEach((sample, i) => {
    const input = shift(sample.pixels, Number(offset));
    const answer = classify(input, train, mode === "aligned", data.k);
    assert.equal(answer.guess, errors.get(i) ?? sample.label, key + " image " + i);
    assert.equal(new Set(answer.nearest.map(x => x.index)).size, data.k);
  });
  assert.deepEqual(data.runs[key].errors, [...errors.keys()]);
  assert.equal(data.runs[key].correct, result.correct);
  console.log(key, test.length, "predictions match Python");
}
