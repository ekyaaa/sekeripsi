import { getCategoryShortLabel, getStatusLabel } from "../constants/revisions";
import type {
  HighlightCategory,
  HighlightColor,
  HighlightMode,
  HighlightRect,
  RevisionBackendMode,
  RevisionHighlightRecord,
  RevisionStatus,
  SnapshotRecord,
  StaticRevisionsManifest,
  SyncedDocument,
} from "../types";
import { withBaseUrl } from "../utils/assetUrl";

export class ApiUnavailableError extends Error {
  constructor(message = "Server revisi lokal belum berjalan (jalankan lewat npm run dev).") {
    super(message);
    this.name = "ApiUnavailableError";
  }
}

let cachedStaticManifest: StaticRevisionsManifest | null = null;
let cachedStaticDocKey: string | null = null;

async function requestJson<T>(input: string, init?: RequestInit): Promise<T> {
  let res: Response;
  try {
    res = await fetch(input, {
      ...init,
      headers: {
        "Content-Type": "application/json",
        ...(init?.headers ?? {}),
      },
    });
  } catch {
    throw new ApiUnavailableError();
  }

  const contentType = res.headers.get("content-type") ?? "";
  if (!contentType.includes("application/json")) {
    if (!res.ok) {
      throw new ApiUnavailableError();
    }
    throw new Error("Respons server revisi tidak valid.");
  }

  const data = (await res.json()) as T & { error?: string };
  if (!res.ok) {
    throw new Error(data.error || `Permintaan gagal (${res.status})`);
  }
  return data;
}

async function loadStaticManifest(forceRefresh = false): Promise<StaticRevisionsManifest | null> {
  if (cachedStaticManifest && !forceRefresh) {
    return cachedStaticManifest;
  }
  try {
    const res = await fetch(withBaseUrl("revisions-static/manifest.json"), {
      cache: "no-store",
    });
    if (!res.ok) return null;
    const contentType = res.headers.get("content-type") ?? "";
    if (!contentType.includes("application/json")) return null;
    const data = (await res.json()) as StaticRevisionsManifest;
    if (!Array.isArray(data.snapshots) || !Array.isArray(data.highlights)) {
      return null;
    }
    cachedStaticManifest = {
      ...data,
      snapshots: data.snapshots.map((snap) => ({
        ...snap,
        pdfUrl: withBaseUrl(snap.pdfUrl),
        docUrl: withBaseUrl(snap.docUrl),
      })),
    };
    cachedStaticDocKey = data.generatedAt;
    return cachedStaticManifest;
  } catch {
    return null;
  }
}

export async function detectRevisionBackendMode(): Promise<RevisionBackendMode> {
  if (import.meta.env.VITE_READONLY === "1") {
    const manifest = await loadStaticManifest(true);
    return manifest ? "readonly" : "offline";
  }
  try {
    const res = await requestJson<{ ok: boolean }>("/api/health");
    if (res.ok) {
      cachedStaticManifest = null;
      return "readwrite";
    }
  } catch {
    // Fall through to static manifest check
  }
  const manifest = await loadStaticManifest(true);
  return manifest ? "readonly" : "offline";
}

export async function fetchSnapshots(
  docSlug: string,
  mode: RevisionBackendMode
): Promise<SnapshotRecord[]> {
  if (mode === "readonly") {
    const manifest = await loadStaticManifest();
    return (manifest?.snapshots ?? []).filter((s) => s.docSlug === docSlug);
  }
  if (mode === "offline") return [];
  const data = await requestJson<{ snapshots: SnapshotRecord[] }>(
    `/api/snapshots?doc=${encodeURIComponent(docSlug)}`
  );
  return data.snapshots;
}

export async function createPinnedSnapshot(payload: {
  docSlug: string;
  sourceHash: string;
  label?: string;
  reviewer?: string;
  sessionDate?: string;
}): Promise<SnapshotRecord> {
  const data = await requestJson<{ snapshot: SnapshotRecord }>("/api/snapshots", {
    method: "POST",
    body: JSON.stringify(payload),
  });
  return data.snapshot;
}

export async function fetchSnapshotDocument(
  snapshot: SnapshotRecord,
  mode: RevisionBackendMode
): Promise<SyncedDocument> {
  if (mode === "readonly") {
    const res = await fetch(withBaseUrl(snapshot.docUrl));
    if (!res.ok) {
      throw new Error("Gagal memuat metadata snapshot statis.");
    }
    return (await res.json()) as SyncedDocument;
  }
  return requestJson<SyncedDocument>(withBaseUrl(snapshot.docUrl));
}

export async function fetchHighlights(params: {
  docSlug: string;
  mode: RevisionBackendMode;
  snapshotId?: string;
  status?: RevisionStatus | "all";
}): Promise<RevisionHighlightRecord[]> {
  if (params.mode === "readonly") {
    const manifest = await loadStaticManifest();
    return (manifest?.highlights ?? []).filter((h) => {
      if (h.docSlug !== params.docSlug) return false;
      if (params.snapshotId && h.snapshotId !== params.snapshotId) return false;
      if (params.status && params.status !== "all" && h.status !== params.status) return false;
      return true;
    });
  }
  if (params.mode === "offline") return [];
  const sp = new URLSearchParams({ doc: params.docSlug });
  if (params.snapshotId) sp.set("snapshotId", params.snapshotId);
  if (params.status && params.status !== "all") sp.set("status", params.status);
  const data = await requestJson<{ highlights: RevisionHighlightRecord[] }>(
    `/api/highlights?${sp.toString()}`
  );
  return data.highlights;
}

export async function createHighlight(payload: {
  docSlug: string;
  sourceHash: string;
  snapshotId?: string | null;
  snapshotLabel?: string;
  page: number;
  mode: HighlightMode;
  rects: HighlightRect[];
  quotedText: string;
  sectionId?: string | null;
  sectionLabel?: string | null;
  color: HighlightColor;
  category: HighlightCategory;
  reviewer: string;
  comment: string;
}): Promise<RevisionHighlightRecord> {
  const data = await requestJson<{ highlight: RevisionHighlightRecord }>("/api/highlights", {
    method: "POST",
    body: JSON.stringify(payload),
  });
  return data.highlight;
}

export async function updateHighlight(
  highlightId: string,
  payload: {
    status?: RevisionStatus;
    color?: HighlightColor;
    category?: HighlightCategory;
    reviewer?: string;
    comment?: string;
    resolutionNote?: string;
    activeSourceHash?: string;
  }
): Promise<RevisionHighlightRecord> {
  const data = await requestJson<{ highlight: RevisionHighlightRecord }>(
    `/api/highlights/${encodeURIComponent(highlightId)}`,
    {
      method: "PATCH",
      body: JSON.stringify(payload),
    }
  );
  return data.highlight;
}

export async function deleteHighlight(
  highlightId: string
): Promise<{ deletedId: string; prunedSnapshot: boolean }> {
  return requestJson<{ deletedId: string; prunedSnapshot: boolean }>(
    `/api/highlights/${encodeURIComponent(highlightId)}`,
    { method: "DELETE" }
  );
}

export async function exportRevisionsMarkdown(
  docSlug: string,
  mode: RevisionBackendMode,
  status?: RevisionStatus | "all"
): Promise<string> {
  if (mode === "readonly") {
    const items = await fetchHighlights({ docSlug, mode, status });
    const lines: string[] = [
      `# Daftar Revisi Bimbingan (${docSlug})`,
      "",
      `Diekspor dari snapshot statis: ${cachedStaticDocKey ?? ""}`,
      `Total item: ${items.length}`,
      "",
    ];
    if (items.length === 0) {
      lines.push("Belum ada catatan revisi yang cocok.");
      return `${lines.join("\n")}\n`;
    }
    items.forEach((item, idx) => {
      const statusLbl = getStatusLabel(item.status);
      const catLbl = getCategoryShortLabel(item.category);
      const locParts = [`Hal. ${item.page}`];
      if (item.sectionLabel) locParts.push(item.sectionLabel);
      if (item.snapshot?.label) {
        locParts.push(`Snapshot: ${item.snapshot.label} (${item.snapshot.sourceHash.slice(0, 8)})`);
      }
      const revPart = item.reviewer ? ` | Pengirim: ${item.reviewer}` : "";
      lines.push(`## ${idx + 1}. [${statusLbl}] ${catLbl} - ${locParts.join(" | ")}${revPart}`);
      if (item.quotedText) lines.push(`> ${item.quotedText}`);
      lines.push(`- Catatan dospem: ${item.comment}`);
      if (item.resolutionNote) lines.push(`- Tindakan revisi: ${item.resolutionNote}`);
      lines.push("");
    });
    return lines.join("\n");
  }

  const sp = new URLSearchParams({ doc: docSlug, format: "markdown" });
  if (status && status !== "all") sp.set("status", status);
  let res: Response;
  try {
    res = await fetch(`/api/highlights/export?${sp.toString()}`);
  } catch {
    throw new ApiUnavailableError();
  }
  if (!res.ok) {
    throw new Error(`Gagal mengekspor Markdown (${res.status})`);
  }
  return res.text();
}

export function resolveSectionForPage(
  doc: SyncedDocument,
  physicalPage: number
): { sectionId: string | null; sectionLabel: string | null } {
  const pageMap = doc.pdfOverlay?.idToPhysicalPage;
  if (!pageMap || !doc.toc || doc.toc.length === 0) {
    return { sectionId: null, sectionLabel: null };
  }

  let bestId: string | null = null;
  let bestLabel: string | null = null;
  let bestPage = -1;

  for (const entry of doc.toc) {
    const entryPage = pageMap[entry.id];
    if (typeof entryPage === "number" && entryPage <= physicalPage && entryPage >= bestPage) {
      bestPage = entryPage;
      bestId = entry.id;
      bestLabel = entry.number ? `${entry.number} ${entry.title}` : entry.title;
    }
  }

  return { sectionId: bestId, sectionLabel: bestLabel };
}
