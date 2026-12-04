import { execFileSync, spawnSync } from "node:child_process";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import process from "node:process";
import { fileURLToPath } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const webDir = path.resolve(__dirname, "..");
const repoRoot = path.resolve(webDir, "..");

function git(args, cwd = repoRoot) {
  return execFileSync("git", args, { cwd, encoding: "utf8" }).trim();
}

function parseGitHubPagesTarget(remoteUrl) {
  const sshMatch = remoteUrl.match(/^git@github\.com:([^/]+)\/([^/]+?)(?:\.git)?$/);
  const httpsMatch = remoteUrl.match(/^https?:\/\/github\.com\/([^/]+)\/([^/]+?)(?:\.git)?$/);
  const match = sshMatch || httpsMatch;
  if (!match) {
    return {
      basePath: "/sekeripsi/",
      pagesUrl: "https://ekyaaa.github.io/sekeripsi/",
    };
  }
  const owner = match[1];
  const repo = match[2];
  const isUserSite = repo.toLowerCase() === `${owner.toLowerCase()}.github.io`;
  const basePath = isUserSite ? "/" : `/${repo}/`;
  const pagesUrl = isUserSite
    ? `https://${owner}.github.io/`
    : `https://${owner}.github.io/${repo}/`;
  return { basePath, pagesUrl };
}

function copyDirContents(srcDir, destDir) {
  for (const entry of fs.readdirSync(srcDir, { withFileTypes: true })) {
    const srcPath = path.join(srcDir, entry.name);
    const destPath = path.join(destDir, entry.name);
    if (entry.isDirectory()) {
      fs.mkdirSync(destPath, { recursive: true });
      copyDirContents(srcPath, destPath);
    } else if (entry.isFile()) {
      fs.copyFileSync(srcPath, destPath);
    }
  }
}

function emptyWorktree(worktreeDir) {
  for (const entry of fs.readdirSync(worktreeDir)) {
    if (entry === ".git") continue;
    fs.rmSync(path.join(worktreeDir, entry), { recursive: true, force: true });
  }
}

function main() {
  const dryRun = process.argv.includes("--dry-run");
  let remoteUrl = "";
  try {
    remoteUrl = git(["remote", "get-url", "origin"]);
  } catch {
    remoteUrl = "";
  }
  const { basePath, pagesUrl } = parseGitHubPagesTarget(remoteUrl);
  const viteBase = process.env.VITE_BASE || basePath;

  console.log(`[deploy:pages] Target URL : ${pagesUrl}`);
  console.log(`[deploy:pages] VITE_BASE  : ${viteBase}`);

  const buildRes = spawnSync("npm", ["run", "build:readonly"], {
    cwd: webDir,
    stdio: "inherit",
    env: {
      ...process.env,
      VITE_BASE: viteBase,
      VITE_READONLY: "1",
    },
  });
  if (buildRes.status !== 0) {
    process.exit(buildRes.status ?? 1);
  }

  const distDir = path.join(webDir, "dist");
  if (!fs.existsSync(path.join(distDir, "index.html"))) {
    console.error("[deploy:pages] dist/index.html tidak ditemukan setelah build.");
    process.exit(1);
  }
  fs.writeFileSync(path.join(distDir, ".nojekyll"), "", "utf8");

  if (dryRun) {
    console.log("[deploy:pages] Dry-run selesai (skip git worktree & push).");
    return;
  }

  const worktreeDir = fs.mkdtempSync(path.join(os.tmpdir(), "sekeripsi-gh-pages-"));
  try {
    try {
      git(["fetch", "origin", "gh-pages"]);
    } catch {
      // Branch gh-pages may not exist on remote yet
    }

    const hasLocalBranch = spawnSync("git", ["show-ref", "--verify", "--quiet", "refs/heads/gh-pages"], {
      cwd: repoRoot,
    }).status === 0;
    const hasRemoteBranch = spawnSync("git", ["show-ref", "--verify", "--quiet", "refs/remotes/origin/gh-pages"], {
      cwd: repoRoot,
    }).status === 0;

    if (hasLocalBranch) {
      git(["worktree", "add", worktreeDir, "gh-pages"]);
      if (hasRemoteBranch) {
        git(["reset", "--hard", "origin/gh-pages"], worktreeDir);
      }
    } else if (hasRemoteBranch) {
      git(["worktree", "add", "--track", "-b", "gh-pages", worktreeDir, "origin/gh-pages"]);
    } else {
      git(["worktree", "add", "--orphan", "-b", "gh-pages", worktreeDir]);
    }

    emptyWorktree(worktreeDir);
    copyDirContents(distDir, worktreeDir);

    git(["add", "--all"], worktreeDir);
    const hasDiff = spawnSync("git", ["diff", "--cached", "--quiet"], { cwd: worktreeDir }).status !== 0;
    if (hasDiff) {
      const stamp = new Date().toISOString();
      git(["commit", "-m", `deploy: update GitHub Pages read-only preview (${stamp})`], worktreeDir);
      git(["push", "-u", "origin", "gh-pages"], worktreeDir);
      console.log(`[deploy:pages] Berhasil push ke origin/gh-pages.`);
    } else {
      git(["push", "-u", "origin", "gh-pages"], worktreeDir);
      console.log("[deploy:pages] Tidak ada perubahan baru pada dist/; gh-pages sudah mutakhir.");
    }

    console.log(`[deploy:pages] Link GitHub Pages: ${pagesUrl}`);
  } finally {
    try {
      git(["worktree", "remove", "--force", worktreeDir]);
    } catch {
      fs.rmSync(worktreeDir, { recursive: true, force: true });
    }
  }
}

main();
