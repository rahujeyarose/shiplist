#!/usr/bin/env node
// shiplist UI check: opens your page in a real Chrome and tests how it behaves.
//
//   node ui.mjs https://your-site.example
//
// Needs Node 22 or later and Google Chrome (or Chromium or Edge). Installs nothing.
// It presses links and buttons in a throwaway browser profile with no sign-in, and blocks
// POST and other write requests. It cannot block WebSocket messages.
// Use it only on sites you own or have permission to test.
import { spawn } from "node:child_process";
import { existsSync, mkdtempSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";

const CHROMES = [
  process.env.CHROME_PATH,
  "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
  "/Applications/Chromium.app/Contents/MacOS/Chromium",
  "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
  "/usr/bin/google-chrome", "/usr/bin/google-chrome-stable", "/usr/bin/chromium", "/usr/bin/chromium-browser",
  "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe",
  "C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe",
];
const DESKTOP = { width: 1280, height: 800, deviceScaleFactor: 1, mobile: false };
const PHONE = { width: 375, height: 667, deviceScaleFactor: 2, mobile: true };
const DOT = { green: "🟢 Green", orange: "🟠 Orange", red: "🔴 Red", na: "⚪ N/A" };

const stop = (message) => { console.error(message); process.exit(2); };
const wait = (ms) => new Promise((done) => setTimeout(done, ms));
// text from the page goes into a table that people and AI tools read, so keep it short and inert
const clean = (text) => String(text).replace(/[|`<>\r\n]+/g, " ").replace(/\s+/g, " ").trim().slice(0, 50);
const list = (items) => [...new Set(items.map(clean))].slice(0, 3).join(", ") + (new Set(items).size > 3 ? " and more" : "");

const address = process.argv[2] || "";
if (!/^(https?|file):\/\//.test(address)) stop("Usage: node ui.mjs https://your-site.example (the address must start with http)");
if (typeof WebSocket === "undefined") stop("This needs Node 22 or later.");
const chrome = CHROMES.find((path) => path && existsSync(path));
if (!chrome) stop("No Chrome found. Install Google Chrome, or set CHROME_PATH to it.");

// ---- a very small DevTools protocol client ----
const profile = mkdtempSync(join(tmpdir(), "shiplist-ui-"));
const browser = spawn(chrome, ["--headless=new", "--remote-debugging-port=0", `--user-data-dir=${profile}`,
  "--no-first-run", "--no-default-browser-check", "--disable-extensions", "--hide-scrollbars", "about:blank"],
  { stdio: ["ignore", "ignore", "pipe"] });
process.on("exit", () => {
  browser.kill("SIGKILL");
  try { rmSync(profile, { recursive: true, force: true }); } catch {}
});
const endpoint = await new Promise((resolve) => {
  let heard = "";
  const giveUp = setTimeout(() => stop("Chrome did not start."), 30000);
  browser.stderr.on("data", (chunk) => {
    heard += chunk;
    const found = heard.match(/DevTools listening on (ws:\/\/\S+)\s/); // the whole line has arrived
    if (!found) return;
    clearTimeout(giveUp);
    resolve(found[1]);
  });
});
const socket = new WebSocket(endpoint);
await new Promise((resolve) => socket.addEventListener("open", resolve));
let count = 0, session = null, problems = [], loaded = null;
const waiting = new Map();
function send(method, params = {}, sessionId = session) {
  const id = ++count;
  socket.send(JSON.stringify({ id, method, params, ...(sessionId && { sessionId }) }));
  return new Promise((resolve, reject) => waiting.set(id, { resolve, reject }));
}
socket.addEventListener("message", ({ data }) => {
  const { id, result, error, method, params } = JSON.parse(data);
  if (id) {
    const call = waiting.get(id);
    waiting.delete(id);
    return error ? call?.reject(new Error(error.message)) : call?.resolve(result);
  }
  const ignore = () => {};
  if (method === "Page.loadEventFired") loaded?.();
  if (method === "Page.javascriptDialogOpening") send("Page.handleJavaScriptDialog", { accept: false }).catch(ignore);
  if (method === "Fetch.requestPaused") {
    const reading = ["GET", "HEAD", "OPTIONS"].includes(params.request.method);
    send(reading ? "Fetch.continueRequest" : "Fetch.failRequest",
      { requestId: params.requestId, ...(!reading && { errorReason: "BlockedByClient" }) }).catch(ignore);
  }
  if (method === "Runtime.exceptionThrown") problems.push(params.exceptionDetails.exception?.description || params.exceptionDetails.text);
  if (method === "Runtime.consoleAPICalled" && params.type === "error") problems.push(params.args.map((a) => a.value ?? a.description).join(" "));
  if (method === "Network.responseReceived" && params.response.status >= 400) problems.push(`${params.response.status} ${params.response.url}`);
});

const { targetId } = await send("Target.createTarget", { url: "about:blank" }, null);
({ sessionId: session } = await send("Target.attachToTarget", { targetId, flatten: true }, null));
for (const domain of ["Page", "Runtime", "Network", "DOM", "Accessibility"]) await send(`${domain}.enable`);
await send("Fetch.enable", { patterns: [{ urlPattern: "*" }] });

// run a function inside the page and bring its answer back
async function inPage(fn, ...args) {
  const { result, exceptionDetails } = await send("Runtime.evaluate", {
    expression: `(${fn})(...${JSON.stringify(args)})`, returnByValue: true, awaitPromise: true,
  });
  if (exceptionDetails) throw new Error(exceptionDetails.exception?.description || exceptionDetails.text);
  return result.value;
}
async function open(url, { screen = DESKTOP, scheme = "light", motion = "no-preference" } = {}) {
  await send("Emulation.setDeviceMetricsOverride", screen);
  await send("Emulation.setEmulatedMedia", { features: [
    { name: "prefers-color-scheme", value: scheme }, { name: "prefers-reduced-motion", value: motion }] });
  await send("Page.navigate", { url: "about:blank" }); // so that a #part of the same page loads afresh
  const done = new Promise((resolve) => loaded = resolve);
  const { errorText } = await send("Page.navigate", { url });
  if (errorText) stop(`Could not open ${url} (${errorText})`);
  await Promise.race([done, wait(15000)]);
  await wait(900); // let entrance animations finish
}
async function press(key, code, windowsVirtualKeyCode) {
  await send("Input.dispatchKeyEvent", { type: "rawKeyDown", key, code, windowsVirtualKeyCode });
  await send("Input.dispatchKeyEvent", { type: "keyUp", key, code, windowsVirtualKeyCode });
}

// ---- helpers that live inside the page ----
const HELPERS = () => {
  const FOCUSABLE = "a[href],button,input:not([type=hidden]),select,textarea,summary,[tabindex]:not([tabindex='-1'])";
  const seen = (el) => {
    const box = el.getBoundingClientRect();
    return box.width > 0 && box.height > 0 && el.checkVisibility({ opacityProperty: true, visibilityProperty: true }) && !el.closest("[inert]");
  };
  const label = (el) => {
    const words = (el.getAttribute("aria-label") || el.innerText || el.getAttribute("alt") || "").trim().slice(0, 30);
    const kind = el.tagName.toLowerCase() + (el.id ? "#" + el.id : typeof el.className === "string" && el.className ? "." + el.className.split(/\s+/)[0] : "");
    return words ? `${kind} "${words}"` : kind;
  };
  // everything a focus style could change
  const look = (el) => ["", "::before", "::after"].map((part) => {
    const s = getComputedStyle(el, part || null);
    return [s.outlineStyle, s.outlineWidth, s.outlineColor, s.boxShadow, s.borderColor, s.borderWidth,
      s.backgroundColor, s.color, s.textDecoration, s.opacity, s.transform].join();
  }).join();
  window.__shiplist = { FOCUSABLE, seen, label, look };
};
const addHelpers = () => inPage(HELPERS);

// ---- the checks ----
const rows = {};
const row = (key, name, status, evidence) => rows[key] = { name, status, evidence };
const verdict = (key, name, found, bad, good) => row(key, name, found.length ? bad : "green", found.length ? list(found) : good);

await open(address);
await addHelpers();
const loadProblems = [...problems];
const basics = await inPage(() => {
  const view = document.querySelector('meta[name="viewport"]')?.content || "";
  const scale = view.match(/maximum-scale\s*=\s*([\d.]+)/i);
  return {
    missing: [!document.documentElement.lang && "no language set on <html>", !document.title.trim() && "no page title",
      !document.querySelector("h1,[role=heading][aria-level='1']") && "no main heading"].filter(Boolean),
    zoom: /user-scalable\s*=\s*(no|0)/i.test(view) || (scale && +scale[1] < 2) ? [view] : [],
    images: [...document.images].filter((i) => !i.hasAttribute("alt") && __shiplist.seen(i)).map((i) => i.src.split("/").pop().slice(0, 30)),
    anchors: [...document.querySelectorAll('a[href^="#"]')].map((a) => a.getAttribute("href").slice(1))
      .filter((id) => id && !id.startsWith("/") && !id.startsWith("!")),
    broken: [...document.querySelectorAll('a[href^="#"]')].map((a) => a.getAttribute("href"))
      .filter((h) => h.length > 1 && !/^#[\/!]/.test(h) && h !== "#top" && !document.getElementById(decodeURIComponent(h.slice(1))) && !document.getElementsByName(h.slice(1)).length),
    clickOnly: [...document.querySelectorAll("body *")].filter((el) =>
      __shiplist.seen(el) && (el.hasAttribute("onclick") || (getComputedStyle(el).cursor === "pointer" && getComputedStyle(el.parentElement).cursor !== "pointer"))
      && !el.closest(__shiplist.FOCUSABLE + ",label") && !el.querySelector(__shiplist.FOCUSABLE)).map(__shiplist.label),
  };
});
// the page itself, plus the parts of it that open from a #link
const views = [address, ...[...new Set(basics.anchors)].slice(0, 5).map((id) => address.split("#")[0] + "#" + id)];

// keyboard: tab through the page and see that each stop looks different from before
const before = await inPage(() => {
  window.__looks = new Map([...document.querySelectorAll(__shiplist.FOCUSABLE)].map((el) => [el, __shiplist.look(el)]));
  return window.__looks.size;
});
const faint = [], trapped = [];
let last = "", same = 0;
for (let i = 0; i < Math.min(before + 2, 60); i++) {
  await press("Tab", "Tab", 9);
  await wait(350); // focus styles often fade in
  const at = await inPage(() => {
    const el = document.activeElement;
    if (!el || el === document.body || !__looks.has(el)) return null;
    return { name: __shiplist.label(el), unchanged: __shiplist.look(el) === __looks.get(el) };
  });
  if (at?.unchanged) faint.push(at.name);
  same = at && at.name === last ? same + 1 : 0;
  last = at?.name;
  if (same === 3) trapped.push(`the Tab key is stuck on ${at.name}`);
}

// mouse: press the things that open something, close with Escape, and see that no outline is left over
const OPENERS = `a[href^="#"]:not([href="#"]), summary, button:not([type=submit]), [aria-haspopup], [aria-expanded], [data-toggle], [data-bs-toggle]`;
const openers = await inPage((selector) => {
  const risky = /delete|remove|pay\b|buy|order|send|publish|post\b|log ?out|sign ?out|reset|clear|cancel/i;
  return [...document.querySelectorAll(selector)].map((el, index) => ({ index, el }))
    .filter(({ el }) => __shiplist.seen(el) && !risky.test(__shiplist.label(el)) && !(el.tagName === "BUTTON" && el.form))
    .slice(0, 12).map(({ index }) => index);
}, OPENERS);
const ring = () => inPage(() => {
  const el = document.activeElement;
  if (!el || el === document.body || /^(INPUT|TEXTAREA|SELECT)$/.test(el.tagName) || el.isContentEditable) return null;
  const s = getComputedStyle(el);
  const drawn = (s.outlineStyle !== "none" && parseFloat(s.outlineWidth) > 0);
  return el.matches(":focus-visible") && drawn ? __shiplist.label(el) : null;
});
// did the click open something? A new address, an opened panel, or the focus taken somewhere else
const state = () => inPage(() => [location.href, document.querySelectorAll("[aria-expanded=true],dialog[open],details[open]").length].join());
const stuck = [];
for (const index of openers) {
  await open(address);
  await addHelpers();
  const spot = await inPage((selector, i) => {
    const el = document.querySelectorAll(selector)[i];
    if (!el) return null;
    el.scrollIntoView({ block: "center", behavior: "instant" });
    const box = el.getBoundingClientRect();
    const x = box.left + box.width / 2, y = box.top + box.height / 2;
    window.__pressed = el;
    return el.contains(document.elementFromPoint(x, y)) ? { x, y, name: __shiplist.label(el) } : null;
  }, OPENERS, index);
  if (!spot) continue;
  const was = await state();
  for (const type of ["mouseMoved", "mousePressed", "mouseReleased"])
    await send("Input.dispatchMouseEvent", { type, x: spot.x, y: spot.y, button: "left", clickCount: 1 });
  await wait(900);
  await addHelpers(); // the click may have loaded another page
  const after = await ring();
  if (after) stuck.push(`${after} after clicking ${spot.name}`);
  else if (await state() !== was || await inPage(() => document.activeElement !== document.body && document.activeElement !== window.__pressed)) {
    // something opened: close it the usual way
    await press("Escape", "Escape", 27);
    await wait(900);
    const left = await ring();
    if (left) stuck.push(`${left} after Escape`);
  }
}

// how it looks: each view, on a desktop in light and dark, and on a phone
const contrast = () => inPage(() => {
  const paint = document.createElement("canvas").getContext("2d", { willReadFrequently: true });
  const rgba = (colour) => {
    paint.clearRect(0, 0, 1, 1);
    paint.fillStyle = "#000";
    paint.fillStyle = colour;
    paint.fillRect(0, 0, 1, 1);
    const [r, g, b, a] = paint.getImageData(0, 0, 1, 1).data;
    return [r, g, b, a / 255];
  };
  const over = ([r, g, b, a], [x, y, z]) => [r * a + x * (1 - a), g * a + y * (1 - a), b * a + z * (1 - a), 1];
  const light = (c) => c.slice(0, 3).map((v) => (v /= 255) <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4)
    .reduce((sum, v, i) => sum + v * [0.2126, 0.7152, 0.0722][i], 0);
  const behind = (el) => {
    const layers = [];
    for (let at = el; at; at = at.parentElement) {
      const s = getComputedStyle(at);
      if (s.backgroundImage !== "none") return null; // cannot judge text on a picture
      layers.push(rgba(s.backgroundColor));
      if (layers.at(-1)[3] === 1) break;
    }
    const dark = getComputedStyle(document.documentElement).colorScheme.includes("dark") && matchMedia("(prefers-color-scheme: dark)").matches;
    return layers.reverse().reduce((under, layer) => over(layer, under), dark ? [18, 18, 18, 1] : [255, 255, 255, 1]);
  };
  const poor = [];
  for (const el of document.querySelectorAll("body *")) {
    if (!__shiplist.seen(el) || el.closest("svg,[disabled],[aria-hidden=true]")) continue;
    if (![...el.childNodes].some((n) => n.nodeType === 3 && n.textContent.trim().length > 1)) continue;
    const box = el.getBoundingClientRect();
    if (box.width < 3 || box.height < 3) continue; // text kept for screen readers only
    const s = getComputedStyle(el), back = behind(el);
    if (!back) continue;
    const [a, b] = [light(over(rgba(s.color), back)), light(back)];
    const ratio = (Math.max(a, b) + 0.05) / (Math.min(a, b) + 0.05);
    const large = parseFloat(s.fontSize) >= 24 || (parseFloat(s.fontSize) >= 18.6 && +s.fontWeight >= 700);
    if (ratio < (large ? 3 : 4.5)) poor.push(`${__shiplist.label(el)} ${ratio.toFixed(1)}:1`);
  }
  return poor;
});
const unnamed = async () => {
  const { nodes } = await send("Accessibility.getFullAXTree");
  const found = [];
  for (const node of nodes) {
    const role = node.role?.value;
    if (node.ignored || !/^(button|link|textbox|searchbox|combobox|checkbox|radio|switch|slider|menuitem|tab)$/.test(role) || node.name?.value?.trim()) continue;
    const { object } = await send("DOM.resolveNode", { backendNodeId: node.backendDOMNodeId });
    const { result } = await send("Runtime.callFunctionOn", { objectId: object.objectId, returnByValue: true,
      functionDeclaration: "function () { return this.nodeType === 1 && window.__shiplist ? __shiplist.label(this) : 'a field' }" });
    found.push(result.value);
  }
  return found;
};
const dim = [], nameless = [], wide = [], small = [];
for (const url of views) {
  for (const scheme of ["light", "dark"]) {
    await open(url, { scheme });
    await addHelpers();
    dim.push(...(await contrast()).map((found) => `${found} (${scheme})`));
  }
  nameless.push(...await unnamed());
  await open(url, { screen: PHONE });
  await addHelpers();
  const phone = await inPage(() => ({
    extra: document.documentElement.scrollWidth - 375,
    small: [...document.querySelectorAll("a[href],button,input:not([type=hidden]),select,textarea,summary,[role=button]")]
      .filter((el) => {
        const box = el.getBoundingClientRect();
        const inText = getComputedStyle(el).display === "inline" && el.parentElement.textContent.trim().length > el.textContent.trim().length;
        return __shiplist.seen(el) && box.width > 2 && !inText && (box.width < 24 || box.height < 24);
      }).map(__shiplist.label),
  }));
  if (phone.extra > 1) wide.push(`${url.includes("#") ? "#" + url.split("#")[1] : "page"} is ${phone.extra}px too wide`);
  small.push(...phone.small);
}

await open(address, { motion: "reduce" });
const moving = await inPage(() => document.getAnimations().filter((a) => {
  const { iterations, duration } = a.effect.getTiming();
  return a.playState === "running" && (iterations === Infinity || duration > 1000);
}).map((a) => a.animationName || "a script animation"));

if (!openers.length) row("U1", "No outline left behind", "na", "Nothing to open on this page");
else verdict("U1", "No outline left behind", stuck, "orange", "No outline stayed after clicking or Escape");
verdict("U2", "Keyboard focus is visible", faint, "red", "Every Tab stop changes how it looks");
verdict("U3", "Keyboard reaches everything", [...basics.clickOnly, ...trapped], "red", "Nothing is mouse-only and Tab never sticks");
verdict("U4", "Controls have names", nameless, "red", "Every control has a name a screen reader can say");
verdict("U5", "Images have alt text", basics.images, "red", "Every visible image has alt text");
verdict("U6", "Text is readable", dim, "red", "Contrast passes in light and dark");
verdict("U7", "Page basics", basics.missing, "red", "Language, title and heading are set");
verdict("U8", "Zoom is allowed", basics.zoom, "red", "Nothing stops people zooming");
verdict("U9", "Fits a phone", wide, "red", "No sideways scroll at 375px");
verdict("U10", "Tap targets are big enough", small, "orange", "At least 24px each");
verdict("U11", "Reduced motion is respected", moving, "orange", "No long or endless CSS animation");
verdict("U12", "Loads without errors", loadProblems, "red", "No console errors or failed requests");
verdict("U13", "In-page links work", basics.broken, "red", "Every #link has somewhere to go");

const tally = (status) => Object.values(rows).filter((r) => r.status === status).length;
console.log(`# shiplist UI check: ${address}\n`);
console.log(`${DOT.green} ${tally("green")} · ${DOT.orange} ${tally("orange")} · ${DOT.red} ${tally("red")} · ${DOT.na} ${tally("na")}\n`);
console.log("| # | Check | Result | Evidence |\n|---|---|---|---|");
for (const [key, { name, status, evidence }] of Object.entries(rows)) console.log(`| ${key} | ${name} | ${DOT[status]} | ${evidence} |`);
console.log("\nTested in Chrome only. Check the rest by hand: see UI.md.");
process.exit(tally("red") ? 1 : 0);
