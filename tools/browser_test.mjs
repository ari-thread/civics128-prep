// Headless Chrome checks for the practice app, filing-date tool and unlock page.
// Usage: node tools/browser_test.mjs http://127.0.0.1:PORT
import { spawn } from "node:child_process";
import fs from "node:fs";

const BASE = process.argv[2] || "http://127.0.0.1:8788";
const PORT = 9333 + Math.floor(Math.random() * 500);
const profile = fs.mkdtempSync("/tmp/civics-chrome-");
const chrome = spawn("google-chrome", ["--headless=new", "--no-sandbox", "--disable-gpu", "--remote-debugging-port=" + PORT, "--user-data-dir=" + profile, "about:blank"], { stdio: "ignore" });
const sleep = ms => new Promise(r => setTimeout(r, ms));

async function wsUrl() {
  for (let i = 0; i < 50; i++) {
    try { const r = await fetch("http://127.0.0.1:" + PORT + "/json/version"); const j = await r.json(); return j.webSocketDebuggerUrl; } catch (_) { await sleep(200); }
  }
  throw new Error("chrome did not start");
}
const ws = new WebSocket(await wsUrl());
await new Promise(r => ws.onopen = r);
let id = 0; const pending = new Map(); const errors = [];
ws.onmessage = ev => {
  const m = JSON.parse(ev.data);
  if (m.id && pending.has(m.id)) { pending.get(m.id)(m); pending.delete(m.id); }
  if (m.method === "Runtime.exceptionThrown") errors.push(m.params.exceptionDetails.exception?.description || m.params.exceptionDetails.text);
  if (m.method === "Runtime.consoleAPICalled" && m.params.type === "error") errors.push(JSON.stringify(m.params.args));
};
function send(method, params = {}, sessionId) {
  return new Promise(res => { const i = ++id; pending.set(i, res); ws.send(JSON.stringify({ id: i, method, params, sessionId })); });
}
const created = await send("Target.createTarget", { url: "about:blank" });
const targetId = created.result.targetId;
const attached = await send("Target.attachToTarget", { targetId, flatten: true });
const sessionId = attached.result.sessionId;
await send("Runtime.enable", {}, sessionId);
await send("Page.enable", {}, sessionId);
await send("Emulation.setDeviceMetricsOverride", { width: 390, height: 844, deviceScaleFactor: 2, mobile: true }, sessionId);

async function evaluate(expr) { globalThis.lastExpr = expr;
  const r = await send("Runtime.evaluate", { expression: expr, awaitPromise: true, returnByValue: true }, sessionId);
  if (r.result.exceptionDetails) throw new Error(globalThis.lastExpr + " => " + (r.result.exceptionDetails.exception?.description || "eval error"));
  return r.result.result.value;
}
async function goto(path) {
  await send("Page.navigate", { url: BASE + path }, sessionId);
  await sleep(800);
}
const results = [];
function ok(cond, msg) { results.push((cond ? "PASS " : "FAIL ") + msg); if (!cond) process.exitCode = 1; }
const isResult = "document.querySelector('#app h2').textContent.includes('result')";

await goto("/index.html");
await evaluate("localStorage.clear()");
await goto("/index.html");
ok(await evaluate("document.querySelectorAll('#app .mode').length") === 9, "practice menu shows 9 modes");
ok(await evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1"), "no horizontal scroll on phone width");

await evaluate("document.querySelector('[data-mode=cards]').click()");
ok(await evaluate("document.querySelector('#app .q-text').textContent") === "What is the form of government of the United States?", "flashcards start at question 1");
await evaluate("document.querySelector('[data-act=show]').click()");
ok(await evaluate("document.querySelectorAll('#app .answers li').length") === 3, "question 1 shows 3 accepted answers");
await evaluate("(() => { const j = document.getElementById('jump'); j.value = '117'; document.querySelector('[data-act=jump]').click(); })()");
await evaluate("document.querySelector('[data-act=show]').click()");
ok(await evaluate("document.querySelectorAll('#app .answers li').length") === 25, "question 117 shows 25 tribes");
ok(await evaluate("document.querySelector('#app .answers').textContent.includes('bia.gov')"), "question 117 shows the tribe list note");

await evaluate("document.querySelector('[data-act=home]').click()");
await evaluate("document.querySelector('[data-mode=cards20]').click()");
ok(await evaluate("document.querySelector('#app .progress').textContent.includes('of 20')"), "65/20 flashcards have 20 cards");

await evaluate("document.querySelector('[data-act=home]').click()");
await evaluate("document.querySelector('[data-mode=diagnostic]').click()");
let asked = 0;
for (let i = 0; i < 12; i++) {
  if (await evaluate(isResult)) break;
  if (!(await evaluate("!!document.querySelector('[data-act=show]')"))) { console.log("DEBUG", i, await evaluate("document.querySelector('#app').innerHTML")); break; }
  await evaluate("document.querySelector('[data-act=show]').click()");
  await evaluate("document.querySelector('" + (i < 6 ? "[data-act=right]" : "[data-act=wrong]") + "').click()");
  asked++;
}
ok(asked === 10, "diagnostic asks all 10 questions (asked " + asked + ")");
ok(await evaluate(isResult), "diagnostic shows a result");
ok(await evaluate("document.querySelector('#app .q-text').textContent.trim()") === "Passed", "diagnostic with 6 correct passes");

await evaluate("document.querySelector('[data-act=home]').click()");
await evaluate("document.querySelector('[data-mode=interview]').click()");
ok(await evaluate("document.querySelector('#app h2').textContent.includes('part of Pro')"), "practice interview is locked without Pro");

await goto("/unlock.html");
const hasLic = "!!(JSON.parse(localStorage.getItem('civics128-prep-v1')||'{}').license)";
ok(!(await evaluate(hasLic)), "visiting /unlock without a code does not unlock Pro");
await goto("/unlock.html?session_id=not-a-session");
ok(!(await evaluate(hasLic)), "invalid session_id does not unlock Pro");
await goto("/unlock.html?session_id=cs_test_civicsbrowsercheck123");
ok(await evaluate("(JSON.parse(localStorage.getItem('civics128-prep-v1')||'{}').license||{}).provider") === "stripe", "return link with session_id unlocks Pro");
ok(await evaluate("location.search") === "", "session_id is removed from the address after unlock");

await goto("/index.html");
await evaluate("document.querySelector('[data-mode=interview]').click()");
asked = 0;
for (let i = 0; i < 25; i++) {
  if (await evaluate(isResult)) break;
  if (!(await evaluate("!!document.querySelector('[data-act=show]')"))) { console.log("DEBUG", i, await evaluate("document.querySelector('#app').innerHTML"), await evaluate("localStorage.getItem('civics128-prep-v1')")); break; }
  await evaluate("document.querySelector('[data-act=show]').click()");
  await evaluate("document.querySelector('[data-act=right]').click()");
  asked++;
}
ok(asked === 12, "practice interview stops after 12 correct (asked " + asked + ")");
ok(await evaluate("document.querySelector('#app').textContent.includes('reached 12 correct')"), "result explains the early stop");

await evaluate("document.querySelector('[data-mode=interview]').click()");
asked = 0;
for (let i = 0; i < 25; i++) {
  if (await evaluate(isResult)) break;
  if (!(await evaluate("!!document.querySelector('[data-act=show]')"))) { console.log("DEBUG", i, await evaluate("document.querySelector('#app').innerHTML"), await evaluate("localStorage.getItem('civics128-prep-v1')")); break; }
  await evaluate("document.querySelector('[data-act=show]').click()");
  await evaluate("document.querySelector('[data-act=wrong]').click()");
  asked++;
}
ok(asked === 9, "practice interview stops after 9 wrong (asked " + asked + ")");

await evaluate("document.querySelector('[data-act=home]').click()");
await evaluate("document.querySelector('[data-mode=interview20]').click()");
let starsOnly = true; asked = 0;
for (let i = 0; i < 12; i++) {
  if (await evaluate(isResult)) break;
  starsOnly = starsOnly && await evaluate("document.querySelector('#app').textContent.includes('65/20 question')");
  await evaluate("document.querySelector('[data-act=show]').click()");
  await evaluate("document.querySelector('[data-act=right]').click()");
  asked++;
}
ok(starsOnly, "65/20 interview only asks asterisk questions");
ok(asked === 10, "65/20 interview asks all 10 questions (asked " + asked + ")");

await evaluate("document.querySelector('[data-mode=missed]').click()");
ok(await evaluate("document.querySelector('#app h2').textContent.includes('Review missed')"), "missed review opens");
if (await evaluate("!!document.querySelector('[data-act=show]')")) {
  await evaluate("document.querySelector('[data-act=show]').click()");
  await evaluate("document.querySelector('[data-act=knew]').click()");
}
await evaluate("document.querySelector('[data-act=home]').click()");
await evaluate("document.querySelector('[data-mode=history]').click()");
ok(await evaluate("document.querySelectorAll('#app .history tbody tr').length") >= 4, "history lists practice tests");
await evaluate("document.querySelector('[data-act=home]').click()");
await evaluate("document.querySelector('[data-mode=srs]').click()");
ok(await evaluate("document.querySelector('#app h2').textContent.includes('Spaced review')"), "spaced review opens");
await evaluate("document.querySelector('[data-act=home]').click()");
await evaluate("document.querySelector('[data-mode=sheet]').click()");
ok(await evaluate("document.querySelector('#app h2').textContent.includes('Printable review sheet')"), "printable sheet opens");

await goto("/2025-vs-2008-civics-test.html");
async function filing(v) {
  await evaluate("(() => { const d = document.getElementById('filing-date'); d.value = " + JSON.stringify(v) + "; document.getElementById('filing-form').requestSubmit(); })()");
  return evaluate("document.getElementById('filing-result').textContent");
}
let t = await filing("");
ok(t.includes("Please enter"), "missing date asks for a date");
t = await filing("2025-10-19");
ok(t.includes("before October 20, 2025") && t.includes("2008"), "Oct 19, 2025 gives the 2008 rule");
t = await filing("2025-10-20");
ok(t.includes("on or after October 20, 2025") && t.includes("2025 Naturalization") && t.includes("first day"), "Oct 20, 2025 gives the 2025 rule");
t = await filing("2026-12-30");
ok(t.includes("2025 Naturalization Civics Test"), "later date gives the 2025 rule");
t = await filing("2024-01-01");
ok(t.includes("2008 Naturalization Civics Test"), "earlier date gives the 2008 rule");
ok(await evaluate("location.search") === "", "filing date is not put in the URL");

ok(errors.length === 0, "no JavaScript errors: " + errors.join(" | "));
console.log(results.join("\n"));
chrome.kill();
ws.close();
process.exit(process.exitCode || 0);
