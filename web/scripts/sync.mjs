import { existsSync } from "node:fs";
import path from "node:path";
import { spawnSync } from "node:child_process";
import { fileURLToPath } from "node:url";

const repoRoot = fileURLToPath(new URL("../../", import.meta.url));
const isWindows = process.platform === "win32";
const venvPython = isWindows
  ? path.join(repoRoot, ".venv", "Scripts", "python.exe")
  : path.join(repoRoot, ".venv", "bin", "python");
const python = existsSync(venvPython) ? venvPython : isWindows ? "python" : "python3";

const result = spawnSync(
  python,
  [".agents/skills/latex-to-web-sync/scripts/sync_docs.py"],
  {
    cwd: repoRoot,
    stdio: "inherit",
    env: { ...process.env, PYTHONDONTWRITEBYTECODE: "1" },
  }
);
if (result.error) console.error(result.error.message);
process.exitCode = result.status ?? 1;
