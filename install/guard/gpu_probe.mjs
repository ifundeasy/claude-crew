// gpu_probe.mjs: the browser half of `ccrew gpu` (next to gpu.py). It never decides anything: it reports.
//
//   node gpu_probe.mjs resolve [PATH]        find the project's Playwright (no browser, no package code runs)
//   node gpu_probe.mjs probe PKG_DIR CONFIG  launch one browser, print the WebGL renderer, close the browser
//
// resolve prints one JSON line: {name, version, dir, coreDir} or {error}. PATH is a `playwright` or `playwright-core`
// folder; without it the package is resolved from the current folder the way Node would.
// probe prints one JSON line: {renderer, vendor, api, browser} or {error}. CONFIG is JSON: {channel?, args[], timeoutMs,
// graceMs?}; the process stops itself (exit 3, with an {error} line) after timeoutMs + graceMs (default 10 s).
// The environment of this process is what the browser inherits (gpu.py sets the candidate's variables).
//
// The renderer is UNMASKED_RENDERER_WEBGL (MDN, WEBGL_debug_renderer_info, accessed 2026-12-12). When the extension is
// missing the probe reports an error instead of the masked GL_RENDERER, because a masked string proves nothing.
// Standard Node only; no dependency.
import { createRequire } from 'node:module';
import { readFileSync } from 'node:fs';
import path from 'node:path';

const PACKAGES = ['playwright-core', 'playwright'];
const firstLine = (e) => String((e && e.message) || e).split('\n')[0].slice(0, 300);
const emit = (o) => { process.stdout.write(JSON.stringify(o) + '\n'); };

function resolvePackage(explicit) {
  let packageJson;
  if (explicit) {
    packageJson = path.join(path.resolve(explicit), 'package.json');
  } else {
    const from = createRequire(path.join(process.cwd(), 'noop.js'));
    for (const name of PACKAGES) {
      try { packageJson = from.resolve(`${name}/package.json`); break; } catch { /* try the next name */ }
    }
    if (!packageJson) throw new Error('playwright-core or playwright is not installed here (npm install it in the project)');
  }
  const pkg = JSON.parse(readFileSync(packageJson, 'utf8'));
  if (!PACKAGES.includes(pkg.name)) throw new Error(`${path.dirname(packageJson)} is not playwright or playwright-core`);
  const coreJson = pkg.name === 'playwright-core'
    ? packageJson : createRequire(packageJson).resolve('playwright-core/package.json');
  const core = JSON.parse(readFileSync(coreJson, 'utf8'));
  return { name: pkg.name, version: core.version, dir: path.dirname(packageJson), coreDir: path.dirname(coreJson) };
}

// Runs inside the page. WebGL2 first, WebGL1 second.
function readRenderer() {
  const canvas = document.createElement('canvas');
  const gl = canvas.getContext('webgl2') || canvas.getContext('webgl');
  if (!gl) return { error: 'WebGL is not available' };
  const ext = gl.getExtension('WEBGL_debug_renderer_info');
  if (!ext) return { error: 'WEBGL_debug_renderer_info is not available, so the renderer is masked' };
  return {
    renderer: String(gl.getParameter(ext.UNMASKED_RENDERER_WEBGL)),
    vendor: String(gl.getParameter(ext.UNMASKED_VENDOR_WEBGL)),
    api: typeof WebGL2RenderingContext !== 'undefined' && gl instanceof WebGL2RenderingContext ? 'webgl2' : 'webgl',
  };
}

async function probe(dir, rawConfig) {
  const config = JSON.parse(rawConfig);
  // The probe bounds itself even when its parent is gone: launch timeout plus a grace period, then exit. The browser
  // is a child over a pipe, so it exits with this process. (gpu.py also kills the whole process group.)
  const limitMs = config.timeoutMs + (config.graceMs ?? 10_000);
  setTimeout(() => { emit({ error: `the probe exceeded ${limitMs} ms and stopped itself` }); process.exit(3); }, limitMs).unref();
  const { chromium } = createRequire(import.meta.url)(dir);
  let browser;
  try {
    browser = await chromium.launch({
      headless: true,
      timeout: config.timeoutMs,
      args: config.args || [],
      ...(config.channel ? { channel: config.channel } : {}),
    });
    const page = await browser.newPage();
    const info = await page.evaluate(readRenderer);
    emit({ ...info, browser: browser.version() });
  } catch (e) {
    emit({ error: firstLine(e) });
  } finally {
    if (browser) await browser.close().catch(() => {});
  }
}

const [mode, ...rest] = process.argv.slice(2);
try {
  if (mode === 'resolve') emit(resolvePackage(rest[0]));
  else if (mode === 'probe' && rest.length === 2) await probe(rest[0], rest[1]);
  else emit({ error: 'usage: gpu_probe.mjs resolve [PATH] | probe PKG_DIR CONFIG_JSON' });
} catch (e) {
  emit({ error: firstLine(e) });
}
process.exit(0);
