import { spawn } from "node:child_process";
import path from "node:path";
import process from "node:process";
import { fileURLToPath } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const webDir = path.resolve(__dirname, "..");
const repoRoot = path.resolve(webDir, "..");

function runSync() {
  return new Promise((resolve, reject) => {
    const syncProc = spawn(
      "python3",
      [
        "../.agents/skills/latex-to-web-sync/scripts/sync_docs.py",
        "--repo-root",
        "..",
        "--out-dir",
        "web/src/generated",
        "--public-dir",
        "web/public",
      ],
      { cwd: webDir, stdio: "inherit", env: { ...process.env, PYTHONDONTWRITEBYTECODE: "1" } }
    );
    syncProc.on("exit", (code) => {
      if (code === 0) resolve();
      else reject(new Error(`sync_docs.py keluar dengan kode ${code}`));
    });
    syncProc.on("error", reject);
  });
}

async function main() {
  await runSync();

  const apiProc = spawn(
    "python3",
    ["server/revision_server.py", "--repo-root", repoRoot, "--host", "127.0.0.1", "--port", "5174"],
    { cwd: webDir, stdio: "inherit", env: { ...process.env, PYTHONDONTWRITEBYTECODE: "1" } }
  );

  const viteBin = path.join(webDir, "node_modules", ".bin", "vite");
  const viteProc = spawn(viteBin, [], {
    cwd: webDir,
    stdio: "inherit",
    env: process.env,
  });

  let shuttingDown = false;
  const shutdown = (signal) => {
    if (shuttingDown) return;
    shuttingDown = true;
    for (const child of [viteProc, apiProc]) {
      if (child && !child.killed) {
        child.kill(signal || "SIGTERM");
      }
    }
  };

  process.on("SIGINT", () => shutdown("SIGINT"));
  process.on("SIGTERM", () => shutdown("SIGTERM"));

  viteProc.on("exit", (code) => {
    shutdown("SIGTERM");
    process.exit(code ?? 0);
  });

  apiProc.on("exit", (code) => {
    if (!shuttingDown && code !== 0) {
      console.error(`[revision_server] berhenti dengan kode ${code}`);
    }
  });
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
