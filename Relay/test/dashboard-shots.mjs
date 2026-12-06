// Full-size screenshots of the dashboard on a LOCAL relay (T117): 1600 and 375 px wide, light and dark.
// It drives a headless Chrome (or Edge) through the DevTools protocol. Node 22+, no packages.
//
//   node Relay/test/dashboard-shots.mjs <stats.json> <out folder> [relay address]
//
// <stats.json> holds the local relay's key as "stats_key" (the file the curl tests take with
// --stats-config), so the key is never on a command line. The relay address is that file's "relay",
// or the third argument, or http://127.0.0.1:8787. The script refuses any address but 127.0.0.1 or
// localhost, because it puts the key in the browser it starts. That browser uses a profile folder
// of its own, which the script deletes when it is done.
//
// For each width and colour scheme it prints whether the page scrolls sideways, and writes the page
// as PNG pieces: <out>/<width>-<scheme>-<n>.png. A phone piece is at twice the size, as on a phone.
// Set CHROME to the browser's path if the script can't find one.
import { spawn } from "node:child_process";
import { existsSync, mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import os from "node:os";
import path from "node:path";

const [configPath, out, relayArg] = process.argv.slice(2);
if (!configPath || !out) {
	console.error("usage: node Relay/test/dashboard-shots.mjs <stats.json> <out folder> [relay address]");
	process.exit(2);
}
const config = JSON.parse(readFileSync(configPath, "utf8"));
const relay = (relayArg || config.relay || "http://127.0.0.1:8787").replace(/\/+$/, "");
if (!["127.0.0.1", "localhost", "[::1]"].includes(new URL(relay).hostname)) {
	console.error(`${relay} is not a local relay. This script runs only against 127.0.0.1 or localhost.`);
	process.exit(2);
}
const browsers = [
	process.env.CHROME,
	"C:/Program Files/Google/Chrome/Application/chrome.exe",
	"C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe",
	"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
	"/usr/bin/google-chrome",
	"/usr/bin/chromium",
];
const browser = browsers.find((p) => p && existsSync(p));
if (!browser) {
	console.error("no Chrome or Edge found; set CHROME to the browser's path");
	process.exit(2);
}

const PORT = Number(process.env.DEVTOOLS_PORT || 9333);
const profile = mkdtempSync(path.join(os.tmpdir(), "nhos-dashboard-shots-"));
mkdirSync(out, { recursive: true });
const chrome = spawn(browser, ["--headless=new", `--remote-debugging-port=${PORT}`, `--user-data-dir=${profile}`,
	"--no-first-run", "--no-default-browser-check", "--disable-gpu", "--hide-scrollbars", "about:blank"], { stdio: "ignore" });
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

let failed = false;
try {
	let targets;
	for (let i = 0; i < 50 && !targets; i++) {
		try { targets = await (await fetch(`http://127.0.0.1:${PORT}/json`)).json(); } catch { await sleep(200); }
	}
	if (!targets) throw new Error("the browser did not open its DevTools port");
	const ws = new WebSocket(targets.find((t) => t.type === "page").webSocketDebuggerUrl);
	await new Promise((resolve, reject) => { ws.addEventListener("open", resolve); ws.addEventListener("error", reject); });
	let id = 0;
	const waiting = new Map();
	ws.addEventListener("message", (m) => {
		const msg = JSON.parse(m.data);
		if (msg.id && waiting.has(msg.id)) { waiting.get(msg.id)(msg); waiting.delete(msg.id); }
	});
	const send = (method, params = {}) => new Promise((resolve) => { const n = ++id; waiting.set(n, resolve); ws.send(JSON.stringify({ id: n, method, params })); });
	const evaluate = async (expression) => {
		const r = await send("Runtime.evaluate", { expression, awaitPromise: true, returnByValue: true });
		if (r.result.exceptionDetails) throw new Error(JSON.stringify(r.result.exceptionDetails).slice(0, 600));
		return r.result.result.value;
	};
	// The page has drawn when its last line says how many events it read.
	const drawn = async () => {
		for (let i = 0; i < 100; i++) {
			await sleep(100);
			if (await evaluate(`!!(document.getElementById("readline") && document.getElementById("readline").textContent)`)) return;
		}
		throw new Error(`the page did not draw: ${await evaluate(`document.querySelector("main").innerText.slice(0, 300)`)}`);
	};

	await send("Page.enable");
	await send("Runtime.enable");
	await send("Page.navigate", { url: `${relay}/dashboard` });
	await sleep(800);
	await evaluate(`localStorage.setItem("nhos_stats_key", ${JSON.stringify(String(config.stats_key || ""))})`);

	for (const width of [1600, 375]) {
		for (const scheme of ["light", "dark"]) {
			const phone = width < 500;
			await send("Emulation.setDeviceMetricsOverride", { width, height: 1000, deviceScaleFactor: phone ? 2 : 1, mobile: phone });
			await send("Emulation.setEmulatedMedia", { features: [{ name: "prefers-color-scheme", value: scheme }] });
			await send("Page.reload");
			await drawn();
			const m = await evaluate(`({ w: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth, h: document.documentElement.scrollHeight })`);
			const sideways = m.w > m.cw;
			failed ||= sideways;
			console.log(`${width} px, ${scheme}: the page is ${m.w} px wide in a ${m.cw} px window (${sideways ? "SIDEWAYS SCROLL" : "no sideways scroll"}), ${m.h} px high`);
			const piece = phone ? 1100 : 1250;
			for (let y = 0, n = 1; y < m.h; y += piece, n++) {
				const shot = await send("Page.captureScreenshot", { format: "png", captureBeyondViewport: true,
					clip: { x: 0, y, width, height: Math.min(piece, m.h - y), scale: 1 } });
				const file = path.join(out, `${width}-${scheme}-${n}.png`);
				writeFileSync(file, Buffer.from(shot.result.data, "base64"));
				console.log(`  ${file}`);
			}
		}
	}
	ws.close();
} catch (e) {
	console.error(`dashboard-shots: ${e.message}`);
	failed = true;
} finally {
	chrome.kill();
	await sleep(500);
	try { rmSync(profile, { recursive: true, force: true }); } catch { /* the browser may still hold a file */ }
}
process.exit(failed ? 1 : 0);
