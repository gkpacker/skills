#!/usr/bin/env node

import fs from "node:fs";

const args = process.argv.slice(2);
const limitIndex = args.indexOf("--limit");
const limit =
  limitIndex >= 0 ? Number.parseInt(args[limitIndex + 1] || "", 10) : 20;
const report =
  args.find((arg, index) => arg !== "--limit" && index !== limitIndex + 1) ||
  "_build/test/junit-report.xml";

if (!Number.isInteger(limit) || limit < 1) {
  console.error("--limit must be a positive integer");
  process.exit(2);
}

if (!fs.existsSync(report)) {
  console.error(`JUnit report not found: ${report}`);
  process.exit(1);
}

const xml = fs.readFileSync(report, "utf8");
const decode = (value = "") =>
  value
    .replace(/&lt;/g, "<")
    .replace(/&gt;/g, ">")
    .replace(/&quot;/g, '"')
    .replace(/&#10;/g, "\n")
    .replace(/&#13;/g, "")
    .replace(/&amp;/g, "&");
const attr = (block, name) => {
  const match = block.match(new RegExp(`(?:^|\\s)${name}="([^"]*)"`));
  return match ? decode(match[1]) : "";
};

const tests = [];
const modules = new Map();
const testcasePattern =
  /<testcase\b((?:"[^"]*"|[^>"])*?)\s*(?:\/>|>([\s\S]*?)<\/testcase>)/g;
let match;

while ((match = testcasePattern.exec(xml)) !== null) {
  const attrs = match[1];
  const duration = Number(attr(attrs, "time")) || 0;
  const classname = attr(attrs, "classname") || "(unknown module)";
  const test = {
    classname,
    duration,
    file: attr(attrs, "file"),
    name: attr(attrs, "name") || "(unknown test)",
    skipped: /<skipped\b/.test(match[2] || ""),
  };
  tests.push(test);

  const aggregate = modules.get(classname) || {
    duration: 0,
    skipped: 0,
    tests: 0,
  };
  aggregate.duration += duration;
  aggregate.skipped += test.skipped ? 1 : 0;
  aggregate.tests += 1;
  modules.set(classname, aggregate);
}

const declaredTests = [...xml.matchAll(/<testsuite\b((?:"[^"]*"|[^>"])*?)>/g)]
  .reduce((sum, suite) => sum + (Number(attr(suite[1], "tests")) || 0), 0);

if (tests.length === 0) {
  console.error(`No <testcase> entries found in ${report}`);
  process.exit(1);
}

if (declaredTests !== tests.length) {
  console.error(
    `Parsed ${tests.length} testcases, but JUnit suites declare ${declaredTests}`,
  );
  process.exit(1);
}

const totalDuration = tests.reduce((sum, test) => sum + test.duration, 0);
const moduleRows = [...modules.entries()]
  .map(([name, stats]) => ({ name, ...stats }))
  .sort((left, right) => right.duration - left.duration);
const testRows = [...tests].sort(
  (left, right) => right.duration - left.duration,
);
const topModuleDuration = moduleRows
  .slice(0, 5)
  .reduce((sum, row) => sum + row.duration, 0);
const share = (duration) =>
  totalDuration === 0 ? "0.0%" : `${((duration / totalDuration) * 100).toFixed(1)}%`;

console.log(`JUnit: ${report}`);
console.log(
  `${tests.length} tests, ${modules.size} modules, ${tests.filter((test) => test.skipped).length} skipped, ${totalDuration.toFixed(2)} testcase-seconds`,
);
console.log(
  `Largest module: ${share(moduleRows[0].duration)}; top 5 modules: ${share(topModuleDuration)}`,
);

console.log(`\nSlowest ${Math.min(limit, moduleRows.length)} modules`);
console.table(
  moduleRows.slice(0, limit).map((row) => ({
    module: row.name,
    tests: row.tests,
    skipped: row.skipped,
    seconds: row.duration.toFixed(2),
    share: share(row.duration),
  })),
);

console.log(`\nSlowest ${Math.min(limit, testRows.length)} tests`);
console.table(
  testRows.slice(0, limit).map((test) => ({
    test: `${test.classname} ${test.name}`,
    location: test.file,
    seconds: test.duration.toFixed(3),
  })),
);
