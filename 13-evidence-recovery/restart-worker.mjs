// Test fixture only. The test harness owns a fresh working directory.
import { readFileSync, writeFileSync, realpathSync } from "node:fs";
import { runInNewContext } from "node:vm";
import { fixtureScripts } from "../test-support/fixture-scripts.mjs";

// Refuse direct execution outside the temporary directory passed by the test.
if (!process.argv[3] || realpathSync(process.cwd()) !== realpathSync(process.argv[3])) {
  throw Error("Run node --test test.mjs to create a disposable fixture");
}
const html = readFileSync(new URL("./index.html", import.meta.url), "utf8");
const [core] = fixtureScripts(html, ['<script id="core">', '<script id="ui">']);
const api = {};
runInNewContext(core, api);
const load = name => JSON.parse(readFileSync(name, "utf8"));
const save = (name, value) => writeFileSync(name, JSON.stringify(value));
const job = api.newJob();

if (process.argv[2] === "stop") {
  api.writeItem(job, job.items[0]);
  save("A.json", job.outputs.A);
  save("checkpoint.json", {verified: 1});
  process.exit(75); // Controlled interruption after the first file write.
}
if (process.argv[2] !== "resume") throw Error("Unknown fixture step");

job.checkpoint = load("checkpoint.json").verified;
for (const {id} of job.items) {
  try {
    job.outputs[id] = load(id + ".json");
  } catch (error) {
    if (error.code !== "ENOENT") throw error;
  }
}
const before = api.verifyJob(job);
api.resumeJob(job);
for (const id of job.writes) save(id + ".json", job.outputs[id]);

// Reopen the files before reporting success, even if the hint already said 3.
for (const {id} of job.items) job.outputs[id] = load(id + ".json");
const after = api.verifyJob(job);
if (!after.complete) throw Error("Incomplete output");
save("checkpoint.json", {verified: after.verified});
console.log(JSON.stringify({before: before.rows.map(r => r.status), writes: job.writes, verified: after.verified}));
