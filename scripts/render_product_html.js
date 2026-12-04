#!/usr/bin/env node
/**
 * Fast Sharded Chromium -> FFmpeg MP4 Renderer for AI Product Video Studio.
 *
 * Features:
 * - Zero bundler needed (loads templates/product_showcase.html via local static server)
 * - Deterministic frame-exact `window.renderAt(t)` capture piped straight to FFmpeg
 * - Supports parallel sharding (`--start-frame`, `--end-frame`) for GitHub Actions matrix runners
 * - Supports single-frame smoke preview (`--still <frame>`)
 */
import fs from "node:fs";
import http from "node:http";
import path from "node:path";
import { spawn, execSync } from "node:child_process";
import puppeteer from "puppeteer";

const MIME = {
  ".html": "text/html; charset=utf-8",
  ".js": "application/javascript; charset=utf-8",
  ".css": "text/css; charset=utf-8",
  ".json": "application/json; charset=utf-8",
  ".png": "image/png",
  ".jpg": "image/jpeg",
  ".jpeg": "image/jpeg",
  ".webp": "image/webp",
  ".svg": "image/svg+xml",
};

function parseArgs(argv) {
  const args = {
    campaignDir: null,
    outMp4: null,
    timingsJson: null,
    audioPath: null,
    startFrame: null,
    endFrame: null,
    stillFrame: null,
    stillOut: null,
    format: "jpeg",
    template: path.resolve("templates/product_showcase.html"),
    chrome: process.env.PUPPETEER_EXECUTABLE_PATH || process.env.CHROME_PATH || null,
  };
  const pos = [];
  for (let i = 2; i < argv.length; i++) {
    const a = argv[i];
    if (a === "--timings") args.timingsJson = path.resolve(argv[++i]);
    else if (a === "--audio") args.audioPath = path.resolve(argv[++i]);
    else if (a === "--start-frame") args.startFrame = parseInt(argv[++i], 10);
    else if (a === "--end-frame") args.endFrame = parseInt(argv[++i], 10);
    else if (a === "--still") args.stillFrame = parseInt(argv[++i], 10);
    else if (a === "--still-out") args.stillOut = path.resolve(argv[++i]);
    else if (a === "--format") args.format = argv[++i];
    else if (a === "--template") args.template = path.resolve(argv[++i]);
    else if (a === "--chrome") args.chrome = argv[++i];
    else pos.push(a);
  }
  if (pos.length < 2 && args.stillFrame === null) {
    console.error("Usage: node scripts/render_product_html.js <campaign_dir> <out.mp4> [options]");
    process.exit(1);
  }
  args.campaignDir = path.resolve(pos[0]);
  if (pos[1]) args.outMp4 = path.resolve(pos[1]);
  return args;
}

function resolveExecutable(explicit) {
  if (explicit && fs.existsSync(explicit)) return explicit;
  for (const bin of ["google-chrome", "chromium", "chromium-browser"]) {
    try {
      const p = execSync(`command -v ${bin}`, { stdio: ["ignore", "pipe", "ignore"] })
        .toString("utf8")
        .trim();
      if (p && fs.existsSync(p)) return p;
    } catch (_) {}
  }
  return undefined; // Let puppeteer use its managed chrome-headless-shell
}

function startStaticServer(rootDir) {
  return new Promise((resolve, reject) => {
    const server = http.createServer((req, res) => {
      const cleanUrl = (req.url || "/").split("?")[0];
      const rel = decodeURIComponent(cleanUrl).replace(/^\/+/, "");
      const target = path.resolve(rootDir, rel || "templates/product_showcase.html");
      if (!target.startsWith(path.resolve(rootDir))) {
        res.writeHead(403);
        res.end("Forbidden");
        return;
      }
      fs.readFile(target, (err, data) => {
        if (err) {
          res.writeHead(404);
          res.end("Not found");
          return;
        }
        const ext = path.extname(target).toLowerCase();
        res.writeHead(200, { "Content-Type": MIME[ext] || "application/octet-stream" });
        res.end(data);
      });
    });
    server.on("error", reject);
    server.listen(0, "127.0.0.1", () => {
      const addr = server.address();
      resolve({ server, baseUrl: `http://127.0.0.1:${addr.port}` });
    });
  });
}

async function main() {
  const args = parseArgs(process.argv);
  const repoRoot = process.cwd();
  const prod = JSON.parse(fs.readFileSync(path.join(args.campaignDir, "production.json"), "utf8"));
  const slug = prod.campaign;
  const defaultOutDir = path.resolve("out", slug);
  const timingsPath = args.timingsJson || path.join(defaultOutDir, "vo_timings.json");
  const timings = JSON.parse(fs.readFileSync(timingsPath, "utf8"));

  const width = prod.width || 1080;
  const height = prod.height || 1920;
  const fps = prod.fps || 30;
  const totalFrames = timings.totalFrames || Math.round(timings.totalDurationSec * fps);

  const startF = args.startFrame !== null ? args.startFrame : 0;
  const endF = args.endFrame !== null ? Math.min(totalFrames - 1, args.endFrame) : totalFrames - 1;

  const { server, baseUrl } = await startStaticServer(repoRoot);
  const relTemplate = path.relative(repoRoot, args.template).replace(/\\/g, "/");

  // Map campaign-relative assets to HTTP URLs
  const assetMap = {};
  for (const shot of prod.shots) {
    if (shot.asset) {
      if (/^https?:\/\//i.test(shot.asset)) {
        assetMap[shot.asset] = shot.asset;
      } else {
        const absAsset = path.resolve(args.campaignDir, shot.asset);
        const relAsset = path.relative(repoRoot, absAsset).replace(/\\/g, "/");
        assetMap[shot.asset] = `${baseUrl}/${relAsset}`;
      }
    }
  }

  const execPath = resolveExecutable(args.chrome);
  const browser = await puppeteer.launch({
    headless: true,
    executablePath: execPath,
    args: [
      "--no-sandbox",
      "--disable-setuid-sandbox",
      "--disable-dev-shm-usage",
      "--disable-gpu-sandbox",
      "--headless=new",
    ],
  });

  try {
    const page = await browser.newPage();
    await page.setViewport({ width, height, deviceScaleFactor: 1 });
    await page.goto(`${baseUrl}/${relTemplate}`, { waitUntil: "networkidle2", timeout: 30000 });
    await page.evaluate(
      async (p, t, aMap) => {
        window.initShowcase(p, t, aMap);
        window.renderAt(0);
        await document.fonts.ready;
        const imgs = Array.from(document.querySelectorAll("img"));
        await Promise.all(
          imgs.map((img) =>
            img.complete
              ? Promise.resolve()
              : new Promise((res) => {
                  img.onload = res;
                  img.onerror = res;
                })
          )
        );
      },
      prod,
      timings,
      assetMap
    );

    if (args.stillFrame !== null) {
      const sf = Math.max(0, Math.min(totalFrames - 1, args.stillFrame));
      await page.evaluate((t) => window.renderAt(t), sf / fps);
      const stillPath = args.stillOut || path.join(defaultOutDir, `still_${sf}.png`);
      fs.mkdirSync(path.dirname(stillPath), { recursive: true });
      await page.screenshot({ path: stillPath, type: "png" });
      console.log(`STILL_OK: ${stillPath} (frame ${sf}/${totalFrames})`);
      return;
    }

    fs.mkdirSync(path.dirname(args.outMp4), { recursive: true });
    const useJpeg = args.format !== "png";
    const ffArgs = [
      "-y",
      "-f",
      "image2pipe",
      "-vcodec",
      useJpeg ? "mjpeg" : "png",
      "-framerate",
      String(fps),
      "-i",
      "-",
    ];
    if (args.audioPath && fs.existsSync(args.audioPath)) {
      ffArgs.push("-i", args.audioPath, "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest");
    }
    const isShard = args.startFrame !== null || args.endFrame !== null;
    ffArgs.push(
      "-c:v",
      "libx264",
      "-preset",
      isShard ? "veryfast" : "fast",
      "-crf",
      isShard ? "12" : "16",
      ...(isShard ? ["-g", "1"] : ["-movflags", "+faststart"]),
      "-pix_fmt",
      "yuv420p",
      args.outMp4
    );

    const ff = spawn("ffmpeg", ffArgs, { stdio: ["pipe", "inherit", "inherit"] });
    const ffDone = new Promise((resolve, reject) => {
      ff.on("error", reject);
      ff.on("close", (code) => (code === 0 ? resolve() : reject(new Error(`ffmpeg exited ${code}`))));
    });

    const cdp = await page.createCDPSession();
    const t0 = Date.now();
    for (let f = startF; f <= endF; f++) {
      const t = f / fps;
      await page.evaluate((sec) => window.renderAt(sec), t);
      const { data } = await cdp.send("Page.captureScreenshot", {
        format: useJpeg ? "jpeg" : "png",
        ...(useJpeg ? { quality: 96, optimizeForSpeed: true } : {}),
      });
      const frameBuf = Buffer.from(data, "base64");
      if (!ff.stdin.write(frameBuf)) {
        await new Promise((r) => ff.stdin.once("drain", r));
      }
    }
    ff.stdin.end();
    await ffDone;
    const elapsed = ((Date.now() - t0) / 1000).toFixed(2);
    console.log(`RENDER_OK: ${args.outMp4} (frames ${startF}-${endF} in ${elapsed}s)`);
  } finally {
    await browser.close();
    server.close();
  }
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
