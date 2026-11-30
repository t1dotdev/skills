#!/usr/bin/env node
// Films a region of a page over time, so a looping scene can be judged from stills.
// No dependencies: Node 22 or later, and Chrome or Chromium (set CHROME to its path if it is not found).
//
//   node film.mjs <url> <selector> [--out film] [--width 1440] [--height 1000]
//                 [--frames 24] [--every 500] [--wait 4000] [--scale 0.5] [--reduced]
//
// Loads <url>, waits --wait ms for it to hydrate, scrolls <selector> to the middle of the
// viewport, then saves --frames PNGs --every ms apart as fNN-<ms>ms.png (ms since the scroll)
// and one contact sheet, filmstrip.png. Each frame is the part of <selector> that is on screen.
// --reduced films with prefers-reduced-motion: reduce. A width under 500 is filmed as a phone.
import { spawn } from "node:child_process";
import { existsSync, mkdirSync, mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join, resolve } from "node:path";
import { pathToFileURL } from "node:url";

const [url, selector, ...rest] = process.argv.slice(2);
if (!url || !selector) {
  console.error("usage: node film.mjs <url> <selector> [--out film] [--width 1440] [--height 1000] [--frames 24] [--every 500] [--wait 4000] [--scale 0.5] [--reduced]");
  process.exit(2);
}
const opt = { out: "film", width: 1440, height: 1000, frames: 24, every: 500, wait: 4000, scale: 0.5, reduced: false };
for (let i = 0; i < rest.length; i++) {
  const name = rest[i].replace(/^--/, "");
  if (!(name in opt)) throw new Error(`unknown option ${rest[i]}`);
  opt[name] = name === "reduced" ? true : name === "out" ? rest[++i] : Number(rest[++i]);
}
const out = resolve(opt.out);
mkdirSync(out, { recursive: true });

const chrome =
  process.env.CHROME ??
  [
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    "/usr/bin/google-chrome",
    "/usr/bin/chromium",
    "/usr/bin/chromium-browser",
  ].find(existsSync) ??
  "google-chrome";
const port = 9400 + Math.floor(Math.random() * 400);
const profile = mkdtempSync(join(tmpdir(), "film-"));
const browser = spawn(chrome, ["--headless=new", "--hide-scrollbars", `--remote-debugging-port=${port}`, `--user-data-dir=${profile}`, "about:blank"], { stdio: "ignore" });
const quit = async (code) => {
  // Chrome is still writing its profile until it has gone.
  if (browser.exitCode === null) await new Promise((r) => (browser.once("exit", r), browser.kill()));
  rmSync(profile, { recursive: true, force: true, maxRetries: 5, retryDelay: 100 });
  process.exit(code);
};
browser.on("error", (e) => {
  console.error(`could not start ${chrome}: ${e.message}. Set CHROME to a Chrome or Chromium binary.`);
  process.exit(1);
});

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
let page;
for (let i = 0; i < 50 && !page; i++) {
  await sleep(200);
  try {
    page = (await (await fetch(`http://127.0.0.1:${port}/json`)).json()).find((t) => t.type === "page");
  } catch {}
}
if (!page) {
  console.error("Chrome did not open a debugging port.");
  await quit(1);
}
const ws = new WebSocket(page.webSocketDebuggerUrl);
await new Promise((r) => (ws.onopen = r));
let id = 0;
const waits = new Map();
ws.onmessage = (m) => {
  const d = JSON.parse(m.data);
  waits.get(d.id)?.(d.result ?? d);
};
const send = (method, params = {}) =>
  new Promise((r) => {
    waits.set(++id, r);
    ws.send(JSON.stringify({ id, method, params }));
  });
const evaluate = async (expression) => (await send("Runtime.evaluate", { expression, awaitPromise: true, returnByValue: true })).result?.value;
const shoot = async (file, params) => writeFileSync(file, Buffer.from((await send("Page.captureScreenshot", { format: "png", ...params })).data, "base64"));

await send("Emulation.setDeviceMetricsOverride", { width: opt.width, height: opt.height, deviceScaleFactor: 1, mobile: opt.width < 500 });
if (opt.reduced) await send("Emulation.setEmulatedMedia", { features: [{ name: "prefers-reduced-motion", value: "reduce" }] });
await send("Page.enable");
await send("Page.navigate", { url });
await sleep(opt.wait);

const sel = JSON.stringify(selector);
if (!(await evaluate(`!!document.querySelector(${sel})`))) {
  console.error(`nothing matches ${selector} at ${url}. Page title: ${await evaluate("document.title")}`);
  await quit(1);
}
await evaluate(`document.querySelector(${sel}).scrollIntoView({ block: "center" })`);
const start = Date.now();
await sleep(50);
// The clip is in page coordinates: the part of the region the viewport shows.
const clip = await evaluate(`(() => {
  const r = document.querySelector(${sel}).getBoundingClientRect();
  const top = Math.max(r.top, 0), left = Math.max(r.left, 0);
  return { x: left + scrollX, y: top + scrollY, width: Math.min(r.right, innerWidth) - left, height: Math.min(r.bottom, innerHeight) - top };
})()`);
if (!(clip.width > 0 && clip.height > 0)) {
  console.error(`${selector} is not on screen after scrolling to it.`);
  await quit(1);
}
const names = [];
for (let i = 0; i < opt.frames; i++) {
  const name = `f${String(i).padStart(2, "0")}-${Date.now() - start}ms.png`;
  await shoot(resolve(out, name), { clip: { ...clip, scale: opt.scale } });
  names.push(name);
  await sleep(opt.every);
}

// The contact sheet: every frame in order, each under its own name.
const cell = Math.round(Math.min(clip.width * opt.scale, 480));
const cols = Math.min(names.length, Math.max(1, Math.floor(2400 / (cell + 6))));
const rows = Math.ceil(names.length / cols);
const sheet = resolve(out, "sheet.html");
writeFileSync(
  sheet,
  `<body style="margin:0;background:#333;font:12px monospace;color:#fff"><div style="display:grid;grid-template-columns:repeat(${cols},${cell}px);gap:6px;padding:6px;width:max-content">${names
    .map((n) => `<div><div style="padding:2px 0">${n.replace(".png", "")}</div><img src="${n}" style="width:${cell}px;display:block"></div>`)
    .join("")}</div></body>`,
);
const width = cols * (cell + 6) + 6;
const height = rows * (Math.round((cell * clip.height) / clip.width) + 24) + 12;
await send("Emulation.setDeviceMetricsOverride", { width, height, deviceScaleFactor: 1, mobile: false });
await send("Page.navigate", { url: pathToFileURL(sheet).href });
await sleep(800);
await shoot(resolve(out, "filmstrip.png"), {});
rmSync(sheet);
console.log(resolve(out, "filmstrip.png"));
await quit(0);
