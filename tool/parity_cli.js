#!/usr/bin/env node
/* Parity helper: reads {inputs, meta, pct, skip} JSON on stdin and prints the
 * results of calc.js as JSON. Used by tests/test_tool_parity.py. */
const K = require("./calc.js");
let buf = "";
process.stdin.on("data", (d) => (buf += d));
process.stdin.on("end", () => {
  const { inputs, meta, pct, skip } = JSON.parse(buf);
  const out = {
    compute_all: K.computeAll(inputs, meta, skip),
    sensitivity: K.sensitivity(inputs, meta, pct, skip),
    growth: K.growthProjection(inputs, meta, skip),
  };
  process.stdout.write(JSON.stringify(out));
});
