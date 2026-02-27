const fs = require('fs');
const path = require('path');
const { spawn } = require('child_process');

const puppeteer = require('puppeteer');
const pixelmatch = require('pixelmatch');
const { PNG } = require('pngjs');

const rootDir = path.resolve(__dirname);
const configPath = path.join(rootDir, 'config.json');

function parseArgs(argv) {
  return {
    update: argv.includes('--update'),
    ci: argv.includes('--ci'),
    noServer: argv.includes('--no-server'),
  };
}

function ensureDir(dirPath) {
  fs.mkdirSync(dirPath, { recursive: true });
}

function fileSafeName(input) {
  return input
    .replace(/^https?:\/\//, '')
    .replace(/[^\w.-]+/g, '_')
    .replace(/^_+|_+$/g, '');
}

function readJson(filePath) {
  return JSON.parse(fs.readFileSync(filePath, 'utf8'));
}

function sleep(ms) {
  return new Promise((resolve) => setTimeout(resolve, ms));
}

function waitForServeReady(proc, timeoutMs) {
  return new Promise((resolve, reject) => {
    const start = Date.now();
    let done = false;

    const onData = (data) => {
      const text = data.toString();
      if (done) return;
      if (text.includes('Compiled successfully') || text.includes('Application bundle generation complete')) {
        done = true;
        resolve();
      }
    };

    const onExit = (code) => {
      if (done) return;
      done = true;
      reject(new Error(`Dev server terminato (exit code ${code})`));
    };

    proc.stdout.on('data', onData);
    proc.stderr.on('data', onData);
    proc.on('exit', onExit);

    const interval = setInterval(() => {
      if (done) {
        clearInterval(interval);
        return;
      }
      if (Date.now() - start > timeoutMs) {
        done = true;
        clearInterval(interval);
        reject(new Error('Timeout avvio dev server'));
      }
    }, 250);
  });
}

async function capturePage(browser, url, viewport, outPath) {
  const page = await browser.newPage();
  const logs = { console: [], pageErrors: [], requestFailed: [] };

  page.on('console', (msg) => {
    logs.console.push({
      type: msg.type(),
      text: msg.text(),
    });
  });
  page.on('pageerror', (err) => {
    logs.pageErrors.push({ message: err && err.message ? err.message : String(err) });
  });
  page.on('requestfailed', (req) => {
    logs.requestFailed.push({
      url: req.url(),
      method: req.method(),
      failure: req.failure() ? req.failure().errorText : 'unknown',
    });
  });

  await page.setViewport({ width: viewport.width, height: viewport.height, deviceScaleFactor: 1 });
  await page.goto(url, { waitUntil: 'domcontentloaded' });
  await page.addStyleTag({
    content: `
      * { scroll-behavior: auto !important; }
      *, *::before, *::after { transition: none !important; animation: none !important; caret-color: transparent !important; }
    `,
  });
  if (Array.isArray(viewport.hideSelectors) && viewport.hideSelectors.length) {
    await page.evaluate((selectors) => {
      selectors.forEach((sel) => {
        document.querySelectorAll(sel).forEach((el) => {
          el.style.visibility = 'hidden';
        });
      });
    }, viewport.hideSelectors);
  }
  await sleep(viewport.waitMs || 1000);
  await page.screenshot({ path: outPath, fullPage: true });
  const perf = await page.evaluate(() => {
    const nav = performance.getEntriesByType('navigation')[0];
    if (!nav) return null;
    return {
      domContentLoaded: nav.domContentLoadedEventEnd,
      loadEventEnd: nav.loadEventEnd,
      transferSize: nav.transferSize,
    };
  });
  await page.close();
  return { logs, perf };
}

function diffImages(baselinePath, currentPath, diffPath) {
  const baseline = PNG.sync.read(fs.readFileSync(baselinePath));
  const current = PNG.sync.read(fs.readFileSync(currentPath));

  const width = Math.max(baseline.width, current.width);
  const height = Math.max(baseline.height, current.height);

  const baselineCanvas = new PNG({ width, height });
  const currentCanvas = new PNG({ width, height });
  const diff = new PNG({ width, height });

  PNG.bitblt(baseline, baselineCanvas, 0, 0, baseline.width, baseline.height, 0, 0);
  PNG.bitblt(current, currentCanvas, 0, 0, current.width, current.height, 0, 0);

  const diffPixels = pixelmatch(
    baselineCanvas.data,
    currentCanvas.data,
    diff.data,
    width,
    height,
    { threshold: 0.1 }
  );

  if (diffPixels > 0) {
    fs.writeFileSync(diffPath, PNG.sync.write(diff));
  } else if (fs.existsSync(diffPath)) {
    fs.unlinkSync(diffPath);
  }

  return diffPixels;
}

async function main() {
  const { update, ci, noServer } = parseArgs(process.argv.slice(2));
  const config = readJson(configPath);

  const baselineDir = path.join(rootDir, 'baseline');
  const currentDir = path.join(rootDir, 'current');
  const diffDir = path.join(rootDir, 'diff');

  ensureDir(baselineDir);
  ensureDir(currentDir);
  ensureDir(diffDir);

  const serverProc = noServer
    ? null
    : spawn('npm', ['run', 'start'], {
        cwd: path.resolve(rootDir, '..'),
        shell: process.platform === 'win32',
        stdio: ['ignore', 'pipe', 'pipe'],
        env: { ...process.env, BROWSER: 'none' },
      });

  if (serverProc) {
    try {
      await waitForServeReady(serverProc, 120000);
    } catch (e) {
      serverProc.kill('SIGTERM');
      throw e;
    }
  }

  const browser = await puppeteer.launch({
    headless: true,
    args: ci ? ['--no-sandbox', '--disable-setuid-sandbox'] : [],
  });

  const issues = [];
  const missingBaseline = [];
  const audit = [];

  try {
    for (const pagePath of config.pages) {
      for (const viewport of config.viewports) {
        const url = `${config.baseUrl}${pagePath}`;
        const key = `${fileSafeName(pagePath)}__${viewport.name}.png`;
        const currentPath = path.join(currentDir, key);
        const baselinePath = path.join(baselineDir, key);
        const diffPath = path.join(diffDir, key);

        const { logs, perf } = await capturePage(browser, url, viewport, currentPath);
        audit.push({
          page: pagePath,
          viewport: viewport.name,
          url,
          perf,
          logs,
        });

        if (update || !fs.existsSync(baselinePath)) {
          if (!update && !fs.existsSync(baselinePath)) {
            missingBaseline.push(key);
            continue;
          }
          fs.copyFileSync(currentPath, baselinePath);
          continue;
        }

        const diffPixels = diffImages(baselinePath, currentPath, diffPath);
        if (diffPixels > 0) {
          issues.push({
            page: pagePath,
            viewport: viewport.name,
            diffPixels,
            baseline: path.relative(process.cwd(), baselinePath),
            current: path.relative(process.cwd(), currentPath),
            diff: path.relative(process.cwd(), diffPath),
          });
        }
      }
    }
  } finally {
    await browser.close();
    if (serverProc) {
      serverProc.kill('SIGTERM');
    }
  }

  if (missingBaseline.length) {
    process.stderr.write(
      `Baseline mancanti (${missingBaseline.length}). Esegui: npm run test:visual:update\n` +
      missingBaseline.map((m) => `- ${m}\n`).join('')
    );
    process.exit(2);
  }

  if (issues.length) {
    const reportPath = path.join(rootDir, 'report.json');
    fs.writeFileSync(reportPath, JSON.stringify({ issues, audit }, null, 2));
    process.stderr.write(
      `Regressioni visive rilevate: ${issues.length}. Report: ${path.relative(process.cwd(), reportPath)}\n`
    );
    process.exit(1);
  }

  const reportPath = path.join(rootDir, 'report.json');
  fs.writeFileSync(reportPath, JSON.stringify({ issues: [], audit }, null, 2));
  process.stdout.write('Nessuna regressione visiva rilevata.\n');
}

main().catch((err) => {
  process.stderr.write(`${err && err.stack ? err.stack : err}\n`);
  process.exit(1);
});
