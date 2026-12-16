import { execFileSync } from "node:child_process";
import fs from "node:fs";
import path from "node:path";
import process from "node:process";
import { fileURLToPath } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const repoRoot = path.resolve(__dirname, "..");
const cacheDir = path.join(repoRoot, ".revisions-cache");

const VPS_HOST = process.env.VPS_HOST || "172.93.219.133";
const VPS_USER = process.env.VPS_USER || "root";
const VPS_PORT = process.env.VPS_PORT || "22";
const VPS_APP_DIR = process.env.VPS_APP_DIR || "/opt/sekeripsi/app";
const VPS_DATA_DIR = process.env.VPS_DATA_DIR || "/var/lib/sekeripsi/revisions";
const VPS_SERVICE_USER = process.env.VPS_SERVICE_USER || "sekeripsi";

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

function ssh(remoteCommand) {
  return execFileSync(
    "ssh",
    ["-p", VPS_PORT, "-o", "BatchMode=yes", `${VPS_USER}@${VPS_HOST}`, remoteCommand],
    { cwd: repoRoot, encoding: "utf8", stdio: ["ignore", "pipe", "inherit"] }
  );
}

function buildRemoteExportCommand({ docSlug, status, includeDeleted, format }) {
  const parts = [
    "sudo",
    "-u",
    VPS_SERVICE_USER,
    "PYTHONDONTWRITEBYTECODE=1",
    "python3",
    `"${VPS_APP_DIR}/web/server/revision_server.py"`,
    "--repo-root",
    `"${VPS_APP_DIR}"`,
    "--data-dir",
    `"${VPS_DATA_DIR}"`,
    "export-bundle",
    "--status",
    status,
    "--format",
    format,
  ];
  if (docSlug) {
    parts.push("--doc", docSlug);
  }
  if (includeDeleted) {
    parts.push("--include-deleted");
  }
  return parts.join(" ");
}

function main() {
  const docSlug = readArgValue("--doc").trim();
  if (docSlug && !/^[a-z0-9-]+$/i.test(docSlug)) {
    throw new Error(`Invalid --doc slug: ${docSlug}`);
  }

  fs.mkdirSync(cacheDir, { recursive: true });

  console.log(`[revisions:pull] Pulling redacted revision bundle from ${VPS_USER}@${VPS_HOST}...`);
  const jsonText = ssh(
    buildRemoteExportCommand({
      docSlug,
      status: "all",
      includeDeleted: true,
      format: "json",
    })
  );
  const bundle = JSON.parse(jsonText);

  const markdownText = ssh(
    buildRemoteExportCommand({
      docSlug,
      status: "open",
      includeDeleted: false,
      format: "markdown",
    })
  );

  const jsonPath = path.join(cacheDir, "vps-revisions.json");
  const mdPath = path.join(cacheDir, "open-revisions.md");
  fs.writeFileSync(jsonPath, `${JSON.stringify(bundle, null, 2)}\n`, "utf8");
  fs.writeFileSync(mdPath, `${markdownText.trimEnd()}\n`, "utf8");

  const snapshots = Array.isArray(bundle?.snapshots) ? bundle.snapshots : [];
  const highlights = Array.isArray(bundle?.highlights) ? bundle.highlights : [];
  const openCount = highlights.filter((h) => !h.deletedAt && h.status === "open").length;
  const inProgressCount = highlights.filter((h) => !h.deletedAt && h.status === "in_progress").length;
  const resolvedCount = highlights.filter((h) => !h.deletedAt && h.status === "resolved").length;
  const deletedCount = highlights.filter((h) => Boolean(h.deletedAt)).length;
  const versionSummary = snapshots.length
    ? snapshots.map((s) => `${s.docSlug || "doc"}:${s.versionTag || `v${s.versionNumber}`}${s.pinned ? "*" : ""}`).join(", ")
    : "(none)";

  console.log(`[revisions:pull] schemaVersion=${bundle?.schemaVersion ?? "?"} | snapshots=${snapshots.length} [${versionSummary}]`);
  console.log(
    `[revisions:pull] highlights: open=${openCount}, in_progress=${inProgressCount}, resolved=${resolvedCount}, deleted=${deletedCount}`
  );
  console.log(`[revisions:pull] Wrote ${path.relative(repoRoot, jsonPath)}`);
  console.log(`[revisions:pull] Wrote ${path.relative(repoRoot, mdPath)}`);
}

try {
  main();
} catch (err) {
  console.error(`[revisions:pull] ERROR: ${err instanceof Error ? err.message : String(err)}`);
  process.exit(1);
}
