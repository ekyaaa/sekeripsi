import { execFileSync, spawnSync } from "node:child_process";
import fs from "node:fs";
import path from "node:path";
import process from "node:process";
import { fileURLToPath } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const repoRoot = path.resolve(__dirname, "..");
const webDir = path.join(repoRoot, "web");

const VPS_HOST = process.env.VPS_HOST || "172.93.219.133";
const VPS_USER = process.env.VPS_USER || "root";
const VPS_PORT = process.env.VPS_PORT || "22";
const VPS_APP_DIR = process.env.VPS_APP_DIR || "/opt/sekeripsi/app";
const VPS_DATA_DIR = process.env.VPS_DATA_DIR || "/var/lib/sekeripsi/revisions";
const VPS_SERVICE_USER = process.env.VPS_SERVICE_USER || "sekeripsi";
const SITE_URL = (process.env.SITE_URL || "https://sekeripsi.ekyamuhammad.com").replace(/\/+$/, "");

const skipHealth = process.argv.includes("--skip-health");
const skipRestart = process.argv.includes("--skip-restart");
const skipCitations = process.argv.includes("--skip-citations");
const skipSnapshot = process.argv.includes("--skip-snapshot");

function readArgValue(flag) {
  const args = process.argv.slice(2);
  for (let i = 0; i < args.length; i += 1) {
    if (args[i] === flag && i + 1 < args.length) {
      return args[i + 1];
    }
    if (args[i].startsWith(`${flag}=`)) {
      return args[i].slice(flag.length + 1);
    }
  }
  return "";
}

function resolveChangelog() {
  const fromArg = readArgValue("--changelog").trim();
  if (fromArg) return fromArg;
  const fromEnv = (process.env.DEPLOY_CHANGELOG || "").trim();
  if (fromEnv) return fromEnv;
  try {
    const fromGit = execFileSync("git", ["log", "-1", "--pretty=%s"], {
      cwd: repoRoot,
      encoding: "utf8",
      stdio: ["ignore", "pipe", "ignore"],
    }).trim();
    if (fromGit) return fromGit;
  } catch {
    // ignore if git metadata unavailable
  }
  return "Pembaruan naskah dan aplikasi";
}

function readActiveDocumentSlugs() {
  const indexPath = path.join(webDir, "src", "generated", "index.json");
  if (!fs.existsSync(indexPath)) return [];
  const parsed = JSON.parse(fs.readFileSync(indexPath, "utf8"));
  const docs = Array.isArray(parsed?.documents) ? parsed.documents : [];
  return docs
    .map((d) => String(d?.slug || "").trim())
    .filter((slug) => /^[a-z0-9-]+$/i.test(slug));
}

function run(cmd, args, cwd = repoRoot) {
  const res = spawnSync(cmd, args, {
    cwd,
    stdio: "inherit",
    env: { ...process.env, PYTHONDONTWRITEBYTECODE: "1" },
  });
  if (res.status !== 0) {
    throw new Error(`Command failed (${res.status}): ${cmd} ${args.join(" ")}`);
  }
}

function getPythonBin() {
  const venvPy = path.join(repoRoot, ".venv", "bin", "python");
  return fs.existsSync(venvPy) ? venvPy : "python3";
}

function ssh(command, stdinText = null) {
  return execFileSync(
    "ssh",
    ["-p", VPS_PORT, "-o", "BatchMode=yes", `${VPS_USER}@${VPS_HOST}`, command],
    {
      cwd: repoRoot,
      encoding: "utf8",
      input: stdinText ?? undefined,
      stdio: [stdinText !== null ? "pipe" : "ignore", "pipe", "inherit"],
    }
  ).trim();
}

function rsyncDir(localDir, remoteSubdir, extraArgs = []) {
  const remoteTarget = `${VPS_USER}@${VPS_HOST}:${VPS_APP_DIR}/${remoteSubdir}/`;
  const srcWithSlash = localDir.endsWith("/") ? localDir : `${localDir}/`;
  run("rsync", [
    "-az",
    "--delete",
    ...extraArgs,
    "-e",
    `ssh -p ${VPS_PORT} -o BatchMode=yes`,
    srcWithSlash,
    remoteTarget,
  ]);
}

async function main() {
  if (!/^[a-z0-9_-]+$/i.test(VPS_SERVICE_USER)) {
    throw new Error(`Invalid VPS_SERVICE_USER: ${VPS_SERVICE_USER}`);
  }

  if (!skipCitations) {
    console.log("[deploy:vps] Step 1/6: Verifying PDF-backed citations (--strict)...");
    run(getPythonBin(), [".agents/skills/citation-evidence-verifier/scripts/verify_citations.py", "--strict"]);
  }

  console.log("[deploy:vps] Step 2/6: Building VPS bundle (npm run build:vps)...");
  run("npm", ["run", "build:vps"], webDir);

  const forbiddenStaticDir = path.join(webDir, "dist", "revisions-static");
  if (fs.existsSync(forbiddenStaticDir)) {
    throw new Error(`Security check failed: ${forbiddenStaticDir} must not exist in VPS build.`);
  }

  console.log(`[deploy:vps] Step 3/6: Syncing artifacts to ${VPS_USER}@${VPS_HOST}:${VPS_APP_DIR}...`);
  ssh(
    `mkdir -p "${VPS_APP_DIR}/web/dist" "${VPS_APP_DIR}/web/server" "${VPS_APP_DIR}/web/src/generated" "${VPS_APP_DIR}/web/public/compiled"`
  );

  rsyncDir(path.join(webDir, "dist"), "web/dist");
  rsyncDir(path.join(webDir, "server"), "web/server", [
    "--exclude=__pycache__",
    "--exclude=*.pyc",
  ]);
  rsyncDir(path.join(webDir, "src", "generated"), "web/src/generated");
  rsyncDir(path.join(webDir, "public", "compiled"), "web/public/compiled");

  console.log("[deploy:vps] Step 4/6: Setting permissions & restarting API service...");
  ssh(`chmod 755 /opt/sekeripsi "${VPS_APP_DIR}" "${VPS_APP_DIR}/web" && chmod -R a+rX "${VPS_APP_DIR}/web"`);

  if (!skipRestart) {
    ssh(
      "if systemctl list-unit-files sekeripsi-api.service | grep -q sekeripsi-api.service; then systemctl restart sekeripsi-api.service && systemctl is-active --quiet sekeripsi-api.service; fi"
    );
  }

  if (!skipSnapshot) {
    const slugs = readActiveDocumentSlugs();
    const changelog = resolveChangelog();
    console.log(`[deploy:vps] Step 5/6: Ensuring & pinning versioned snapshots (${slugs.length} docs)...`);
    if (slugs.length === 0) {
      console.log("[deploy:vps]   - No active documents found in web/src/generated/index.json; skipping snapshot pin.");
    } else {
      for (const slug of slugs) {
        const out = ssh(
          `sudo -u "${VPS_SERVICE_USER}" PYTHONDONTWRITEBYTECODE=1 python3 "${VPS_APP_DIR}/web/server/revision_server.py" --repo-root "${VPS_APP_DIR}" --data-dir "${VPS_DATA_DIR}" snapshot ensure-version --doc "${slug}" --pin --reviewer Deploy --changelog-stdin`,
          changelog
        );
        const snap = JSON.parse(out);
        console.log(
          `[deploy:vps]   - ${slug}: ${snap.versionTag || `v${snap.versionNumber}`} (sourceHash=${snap.sourceHash}, id=${snap.id})`
        );
      }
    }
  } else {
    console.log("[deploy:vps] Step 5/6: Skipping snapshot versioning (--skip-snapshot).");
  }

  if (!skipHealth) {
    console.log(`[deploy:vps] Step 6/6: Health check ${SITE_URL}/api/health...`);
    let lastError = null;
    let payload = null;
    for (let attempt = 1; attempt <= 10; attempt += 1) {
      try {
        const resp = await fetch(`${SITE_URL}/api/health`);
        if (resp.ok) {
          payload = await resp.json();
          break;
        }
        lastError = new Error(`Health check HTTP ${resp.status}`);
      } catch (err) {
        lastError = err instanceof Error ? err : new Error(String(err));
      }
      await new Promise((r) => setTimeout(r, 500));
    }
    if (!payload) {
      throw lastError ?? new Error("Health check failed");
    }
    if (!payload.ok || !payload.authRequired) {
      throw new Error(`Unexpected health payload: ${JSON.stringify(payload)}`);
    }
    console.log(`[deploy:vps] OK: ${JSON.stringify(payload)}`);
  }

  console.log(`[deploy:vps] Deployment complete: ${SITE_URL}`);
}

main().catch((err) => {
  console.error(`[deploy:vps] ERROR: ${err.message}`);
  process.exit(1);
});
