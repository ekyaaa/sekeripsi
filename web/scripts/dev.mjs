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
      process.execPath,
      [path.join(__dirname, "sync.mjs")],
      { cwd: webDir, stdio: "inherit", env: process.env }
    );
    syncProc.on("exit", (code) => {
      if (code === 0) resolve();
      else reject(new Error(`Sinkronisasi dokumen keluar dengan kode ${code}`));
    });
    syncProc.on("error", reject);
  });
}

async function main() {
  await runSync();

  const useAuth = process.argv.includes("--auth") || process.env.SEKERIPSI_AUTH_MODE === "required";
  const serverArgs = [
    "server/revision_server.py",
    "--repo-root",
    repoRoot,
    "--host",
    "127.0.0.1",
    "--port",
    "5174",
  ];
  if (useAuth) {
    serverArgs.push("--auth-mode", "required");
    const devDataDir = process.env.SEKERIPSI_DATA_DIR || path.join(repoRoot, ".tmp-auth-revisions");
    serverArgs.push("--data-dir", devDataDir);
  } else if (process.env.SEKERIPSI_DATA_DIR) {
    serverArgs.push("--data-dir", process.env.SEKERIPSI_DATA_DIR);
  }

  const apiProc = spawn(
    "python3",
    serverArgs,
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
