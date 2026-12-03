// Practice #13 UI screenshots (localhost only). Usage: node capture.mjs <before|after> <port>
import { chromium } from "/workspace/p12/tools/node_modules/playwright-core/index.mjs";
import { writeFileSync } from "node:fs";
const [label, port] = [process.argv[2], process.argv[3] || "4313"];
const url = `http://127.0.0.1:${port}/`;
const S = (n) => `/workspace/p13/screens/${n}.png`;
const browser = await chromium.launch({ executablePath: "/usr/bin/google-chrome", headless: true, args: ["--no-sandbox", "--disable-gpu", "--disable-dev-shm-usage"] });
const observed = {};
async function shot(name, viewport, start, duration) {
  const p = await browser.newPage({ viewport, deviceScaleFactor: 1 });
  await p.goto(url, { waitUntil: "networkidle" });
  await p.locator("#start-input").fill(start);
  await p.locator("#duration-input").fill(duration);
  await p.getByRole("button", { name: /check availability/i }).click();
  await p.getByTestId("message").waitFor();
  await p.getByTestId("message").scrollIntoViewIfNeeded();
  observed[name] = { start, duration, reason: (await p.getByTestId("reason-code").textContent()).trim(), message: (await p.getByTestId("message").textContent()).trim() };
  await p.screenshot({ path: S(name) });
  await p.close();
}
try {
  await shot(`${label}_121_desktop`, { width: 1280, height: 860 }, "11:30", "121");
  await shot(`${label}_121_mobile`, { width: 390, height: 844 }, "11:30", "121");
  if (label === "after") {
    await shot(`after_120_desktop`, { width: 1280, height: 860 }, "11:30", "120");
    await shot(`after_0_desktop`, { width: 1280, height: 860 }, "11:30", "0");
  }
  writeFileSync(`/workspace/p13/evidence/ui_observed_${label}.json`, JSON.stringify({ capturedAt: new Date().toISOString(), url, observed }, null, 2));
  console.log(JSON.stringify(observed, null, 2));
} finally { await browser.close(); }
