// Runs inside the page you clicked on. probes.js must be injected first.
// It only reads the page, then removes everything it added, and its last expression is the answer.
(async () => {
  "use strict";
  const g = globalThis;
  const P = g.__shiplistProbes;
  const options = g.__shiplistOptions || {};
  const hadHelper = Object.prototype.hasOwnProperty.call(g, "__shiplist");
  const priorHelper = g.__shiplist;
  const started = Date.now();
  const limit = options.deadlineMs || 8000;
  const remaining = () => Math.max(0, limit - (Date.now() - started));

  // ---- the same text handling as _inert and _few in shiplist.py
  const inert = (text) => Array.from(String(text).replace(/[|`<>\r\n]+/g, " ").replace(/\s+/g, " ").trim()).slice(0, 90).join("");
  const few = (items) => {
    const shown = [];
    for (const item of items) {
      const cleaned = inert(item);
      if (!shown.includes(cleaned)) shown.push(cleaned);
    }
    return shown.slice(0, 3).join(", ") + (new Set(items).size > 3 ? " and more" : "");
  };
  const verdict = (key, name, found, bad, good) => [key, name, found.length ? bad : "green", found.length ? few(found) : good];

  // ---- the row decisions, the same as the *_page_rows functions in shiplist.py
  const uiPageRows = (basics) => [
    verdict("U5", "Images have alt text", basics.images, "red", "Every visible image has alt text"),
    verdict("U7", "Page basics", basics.missing, "red", "Language, title and heading are set"),
    verdict("U8", "Zoom is allowed", basics.zoom, "red", "Nothing stops people zooming"),
    verdict("U13", "In-page links work", basics.broken, "red", "Every #link has somewhere to go"),
  ];

  const designPageRows = (found) => [
    ["R2", "Text is not cut off", found.clipped.length ? "orange" : "green",
      found.clipped.length ? few(found.clipped) : "No text is clipped by its box"],
    ["R3", "Text is a readable size", found.tiny.length ? "orange" : "green",
      found.tiny.length ? few(found.tiny) : "Nothing is smaller than 12px"],
    ["R4", "Controls do not overlap", found.overlaps.length ? "orange" : "green",
      found.overlaps.length ? few(found.overlaps) : "No button or link sits on top of another"],
  ];

  const wcagPageRows = (probe) => {
    const rows = [];
    const row = (key, name, found, bad, good, applies = true, nothing = "") => {
      if (!applies) rows.push([key, name, "na", nothing]);
      else rows.push([key, name, found.length ? bad : "green", found.length ? few(found) : good]);
    };
    row("W1", "Form fields have labels (1.3.1)", probe.unlabelled, "red", "Every field has a label",
      probe.fieldCount > 0, "No form fields on this page");
    rows.push(["W2", "Identity fields say what they are for (1.3.5)", probe.noAutocomplete.length ? "orange" : "green",
      probe.noAutocomplete.length ? few(probe.noAutocomplete) : "Email, phone and password fields carry autocomplete"]);
    rows.push(["W3", "There is a way to skip repeated blocks (2.4.1)", probe.skip ? "green" : "orange",
      probe.skip ? "A main landmark or a skip link is present" : "No <main> and no skip link"]);
    row("W4", "Link text says where it goes (2.4.4)", probe.links, "orange", "No link says only 'click here' or 'more'");
    row("W5", "Headings do not skip levels (1.3.1)", probe.skipped, "orange", "Heading levels go down one at a time");
    row("W7", "Targets are 24px or have space around them (2.5.8)", probe.small, "orange",
      "Small targets have 24px of clear space");
    row("W8", "Visible text is part of the accessible name (2.5.3)", probe.named, "orange",
      "Every aria-label contains the words shown");
    row("W11", "Moving and autoplay media can be stopped (2.2.2)", probe.autoplay, "orange",
      "Media has controls and nothing scrolls on its own", probe.mediaCount > 0, "No video, audio or marquee");
    row("W12", "Video has captions (1.2.2)", probe.uncaptioned, "orange", "Every video has a captions track",
      probe.videoCount > 0, "No video on this page");
    row("W13", "ARIA references point at something real (4.1.2)", probe.bad, "red",
      "Every aria reference resolves and nothing focusable is hidden");
    return rows;
  };

  const primary = (code) => (code || "").split("-")[0].toLowerCase();
  const scriptProblem = (base, lang) => {
    const expected = P.SCRIPTS_OF[primary(lang)];
    if (!expected || base.letters < 20 || base.share < 0.6 || !base.script) return "";
    if (expected.includes(base.script)) return "";
    return "the text is " + base.script + " but lang is " + lang;
  };

  const langPageRows = (base) => {
    let found = [];
    if (!base.lang) found.push("no lang on <html>");
    else if (!/^[A-Za-z]{2,3}(-[A-Za-z0-9]{2,8})*$/.test(base.lang)) found.push("lang=" + base.lang + " is not a valid language code");
    else found = found.concat([scriptProblem(base, base.lang)].filter(Boolean));
    const rows = [["L1", "Page language is declared and matches its text", found.length ? "red" : "green",
      found.length ? few(found) : "lang=" + base.lang + " fits the text"]];
    found = [];
    if (base.charset.toUpperCase() !== "UTF-8") found.push("the page is " + base.charset + ", not UTF-8");
    if (base.mojibake) found.push("garbled characters in the text, a sign of the wrong encoding");
    rows.push(["L2", "Text is UTF-8 and nothing is garbled", found.length ? "red" : "green",
      found.length ? few(found) : "UTF-8 and no garbled characters"]);
    return rows;
  };

  const mobilePageRows = (probe) => {
    const rows = [];
    const name = "Web app manifest makes it installable";
    if (!probe.link) {
      rows.push(["M10", name, "orange", "No web app manifest, so the site cannot be installed"]);
    } else if (!probe.manifest || (Array.isArray(probe.manifest) && !probe.manifest.length) ||
               (typeof probe.manifest === "object" && !Array.isArray(probe.manifest) && !Object.keys(probe.manifest).length)) {
      rows.push(["M10", name, "red", "The manifest could not be read: " + probe.error]);
    } else {
      const m = probe.manifest && typeof probe.manifest === "object" && !Array.isArray(probe.manifest) ? probe.manifest : {};
      const gaps = [];
      if (!(m.name || m.short_name)) gaps.push("no name");
      if (!m.start_url) gaps.push("no start_url");
      if (!["standalone", "fullscreen", "minimal-ui"].includes(m.display)) gaps.push("display is not standalone");
      const sizes = probe.icons.filter((i) => i.ok).map((i) => i.sizes).join(" ");
      for (const want of ["192x192", "512x512"]) if (!sizes.includes(want)) gaps.push("no working " + want.split("x")[0] + "px icon");
      rows.push(["M10", name, gaps.length ? "red" : "green",
        gaps.length ? "The manifest " + few(gaps) : "Name, start_url, display and 192 and 512 icons are in place"]);
    }
    const gaps = [];
    if (!/width\s*=\s*device-width/.test(probe.viewport)) gaps.push("viewport is not width=device-width");
    if (!probe.theme) gaps.push("no theme-color");
    if (!probe.apple) gaps.push("no apple-touch-icon");
    rows.push(["M12", "Phone meta tags are set", gaps.length ? "orange" : "green",
      gaps.length ? few(gaps) : "Viewport, theme-color and apple-touch-icon are set"]);
    const problems = probe.small.concat(probe.zoom);
    rows.push(["M13", "Phone controls follow Material and Human Interface sizes", problems.length ? "orange" : "green",
      problems.length ? few(problems) + ": 44px on iOS, 48px on Android" : "Targets are 44px or more and inputs are 16px or more"]);
    return rows;
  };

  // whole directives only: "max-image-preview:none" hides nothing
  const hides = (value) => value.toLowerCase().split(",").some((part) => /^(?:[\w-]*bot\s*:\s*)?(?:noindex|none)$/.test(part.trim()));
  const hostOf = (address, base) => new URL(address, base).hostname.replace(/^\[|\]$/g, "");

  const seoPageRows = (probe) => {
    const row = (key, name, problems, good, status) =>
      [key, name, status || (problems.length ? "orange" : "green"), problems.join("; ") || good];
    const title = [];
    if (!probe.title) title.push("There is no title");
    else if (P.STARTER_TITLES.includes(probe.title.toLowerCase())) title.push("The title is still the starter one: " + inert(probe.title));
    if (!probe.description) title.push("There is no meta description");
    const share = [["og:title", probe.ogTitle], ["og:description", probe.ogDescription], ["og:image", probe.ogImage]]
      .filter(([, value]) => !value).map(([name]) => name + " is missing");
    const hidden = [];
    if (hides(probe.robots)) hidden.push("A robots meta tag says noindex", "fine if this app is private");
    const s4 = "The canonical address is this site";
    let canonical;
    if (!probe.canonical) {
      canonical = row("S4", s4, [], "No canonical link is set", "na");
    } else if (!/^https?:/i.test(probe.url) || ["localhost", "127.0.0.1", "::1"].includes(hostOf(probe.url))) {
      canonical = row("S4", s4, [], "Not compared: this address is a local copy", "na");
    } else {
      let wrong;
      try {
        const there = hostOf(probe.canonical, probe.url);
        wrong = there === hostOf(probe.url) ? [] : ["The canonical link points to " + inert(there)];
      } catch (e) {
        wrong = ["The canonical link is not a valid address"];
      }
      canonical = row("S4", s4, wrong, "The canonical link points to this site");
    }
    return [
      row("S1", "Title and description say what the page is", title, "The page has its own title and a description"),
      row("S2", "A shared link shows a preview", share, "The three tags are set. The image is not loaded here: the desktop tool checks it"),
      row("S3", "Search engines are not told to stay away", hidden,
        "No noindex meta tag. Headers and robots.txt are not read here: the desktop tool reads them"),
      canonical,
    ];
  };

  const decide = { ui: uiPageRows, design: designPageRows, wcag: wcagPageRows, lang: langPageRows, mobile: mobilePageRows,
    seo: seoPageRows };
  const toObject = ([key, name, status, evidence]) => ({ key, name, status, evidence });

  try {
    // a test can ask for one decision on given probe output, without touching the page
    if (options.decide) return { rows: decide[options.decide.fn](options.decide.data).map(toObject) };

    const order = new Map(P.ROWS.map((r, i) => [r.key, i]));
    const inOrder = (a, b) => order.get(a.key) - order.get(b.key);
    const pageKeys = (letter) => P.ROWS.filter((r) => r.kind === "page" && r.key[0] === letter);
    const rows = [];
    let hitDeadline = false;

    // each probe feeds a few rows; if it cannot run, those rows say so and the others still answer
    const group = async (letter, run, fn) => {
      let data;
      try {
        if (!remaining()) { hitDeadline = true; throw new Error("ran out of time"); }
        data = await run();
      } catch (e) {
        if (/ran out of time/.test(String(e && e.message))) hitDeadline = true;
        for (const r of pageKeys(letter)) rows.push({ key: r.key, name: r.name, status: "error", evidence: "could not run: " + inert(e && e.message || e) });
        return;
      }
      try {
        for (const r of fn(data)) rows.push(toObject(r));
      } catch (e) {
        for (const r of pageKeys(letter)) rows.push({ key: r.key, name: r.name, status: "error", evidence: "could not run: " + inert(e && e.message || e) });
      }
    };

    P.UI_HELPERS();
    await group("U", () => P.UI_BASICS(), uiPageRows);
    await group("R", () => P.DESIGN_PROBE(), designPageRows);
    await group("W", () => P.WCAG_PROBE(false), wcagPageRows);
    await group("L", () => P.LANG_BASICS(), langPageRows);
    await group("M", () => {
      let timer;
      const late = new Promise((_, no) => { timer = setTimeout(() => no(new Error("ran out of time")), remaining()); });
      return Promise.race([P.MOBILE_PROBE(false), late]).finally(() => clearTimeout(timer));
    }, mobilePageRows);
    await group("S", () => P.SEO_PROBE(), seoPageRows);

    for (const r of P.ROWS) if (r.kind === "human") rows.push({ key: r.key, name: r.name, status: "human", evidence: r.note });
    rows.sort(inOrder);
    return {
      url: location.href,
      title: document.title,
      width: innerWidth,
      scheme: matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light",
      loading: document.readyState !== "complete",
      hitDeadline,
      rows,
      desktop: P.ROWS.filter((r) => r.kind === "desktop").map((r) => ({ key: r.key, name: r.name, reason: r.why })),
      folder: P.ROWS.filter((r) => r.kind === "folder").map((r) => r.key),
    };
  } finally {
    delete g.__shiplistProbes;
    delete g.__shiplistOptions;
    if (hadHelper) g.__shiplist = priorHelper; else delete g.__shiplist;
  }
})()
