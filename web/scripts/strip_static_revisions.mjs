import { execFileSync } from "node:child_process";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const webDir = path.resolve(__dirname, "..");
const repoRoot = path.resolve(webDir, "..");

const distStaticRevisions = path.join(webDir, "dist", "revisions-static");
if (fs.existsSync(distStaticRevisions)) {
  fs.rmSync(distStaticRevisions, { recursive: true, force: true });
  console.log(`[build:vps] Removed static revisions from ${distStaticRevisions}`);
}

let commitSha = "";
try {
  commitSha = execFileSync("git", ["rev-parse", "--short", "HEAD"], {
    cwd: repoRoot,
    encoding: "utf8",
  }).trim();
} catch {
  commitSha = "";
}

const generatedDir = path.join(webDir, "src", "generated");
fs.mkdirSync(generatedDir, { recursive: true });
const commitFile = path.join(generatedDir, "deploy-commit.txt");
if (commitSha) {
  fs.writeFileSync(commitFile, `${commitSha}\n`, "utf8");
  console.log(`[build:vps] Wrote deploy commit marker (${commitSha}) to ${commitFile}`);
}
