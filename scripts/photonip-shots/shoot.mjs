/**
 * Screenshot a PhotonIP device run for publication.
 *
 * Two modes:
 *
 *   node shoot.mjs fit  <file-url> <out.png>              the SVG at its own size
 *   node shoot.mjs click <file-url> <out.png> <tab> ...   the viewer, with tabs
 *
 * The viewer needs an HTTP server (it fetches the run's JSON artefacts), so
 * serve the run directory first:
 *
 *   cd <run> && python3 -m http.server 18991
 *
 * Uses the repository's own Playwright, so the browser is the one the tests
 * already use.
 */

import { chromium } from "playwright";

const [, , mode, src, out, ...rest] = process.argv;

const browser = await chromium.launch({ args: ["--no-sandbox", "--disable-dev-shm-usage"] });
const page = await browser.newPage({
  viewport: { width: 1800, height: 1000 },
  deviceScaleFactor: 2,
});

await page.goto(src, { waitUntil: "networkidle" });

if (mode === "fit") {
  const element = await page.$("svg");
  const box = await element.boundingBox();
  await page.setViewportSize({
    width: Math.ceil(box.width),
    height: Math.ceil(box.height),
  });
  await page.waitForTimeout(800);
}

if (mode === "click") {
  for (const label of rest) {
    await page.locator(`text=${label}`).first().click({ timeout: 8000 });
    await page.waitForTimeout(1800);
  }
}

await page.waitForTimeout(1200);
await page.screenshot({ path: out });
await browser.close();
