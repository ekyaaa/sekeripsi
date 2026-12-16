import { getCategoryShortLabel, getStatusLabel } from "../constants/revisions";
import type {
  AuthUser,
  HighlightCategory,
  HighlightColor,
  HighlightMode,
  HighlightRect,
  MagicLinkRecord,
  ManagedUserRecord,
  RevisionBackendMode,
  RevisionHighlightRecord,
  RevisionSessionDetection,
  RevisionStatus,
  SnapshotRecord,
  StaticRevisionsManifest,
  SyncedDocument,
  TimelineEntry,
  UserRole,
} from "../types";
import { withBaseUrl } from "../utils/assetUrl";

export class ApiUnavailableError extends Error {
  constructor(message = "Server revisi lokal belum berjalan (jalankan lewat npm run dev).") {
    super(message);
    this.name = "ApiUnavailableError";
  }
}

export class AuthRequiredError extends Error {
  constructor(message = "Sesi login diperlukan untuk mengakses catatan revisi.") {
    super(message);
    this.name = "AuthRequiredError";
  }
}

let cachedStaticManifest: StaticRevisionsManifest | null = null;
let cachedStaticDocKey: string | null = null;

async function requestJson<T>(input: string, init?: RequestInit): Promise<T> {
  let res: Response;
  try {
    res = await fetch(input, {
      ...init,
      credentials: "same-origin",
      headers: {
        "Content-Type": "application/json",
        "X-Requested-With": "sekeripsi-web",
        ...(init?.headers ?? {}),
      },
    });
  } catch {
    throw new ApiUnavailableError();
  }

  const contentType = res.headers.get("content-type") ?? "";
  if (!contentType.includes("application/json")) {
    if (res.status === 401) {
      throw new AuthRequiredError();
    }
    if (!res.ok) {
      throw new ApiUnavailableError();
    }
    throw new Error("Respons server revisi tidak valid.");
  }

  const data = (await res.json()) as T & { error?: string };
  if (res.status === 401) {
    throw new AuthRequiredError(data.error || "Sesi berakhir. Silakan masuk kembali.");
  }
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

export async function detectRevisionSession(): Promise<RevisionSessionDetection> {
  if (import.meta.env.VITE_READONLY === "1") {
    const manifest = await loadStaticManifest(true);
    return {
      mode: manifest ? "readonly" : "offline",
      authRequired: false,
      user: null,
    };
  }
  try {
    const res = await requestJson<{
      ok: boolean;
      authRequired?: boolean;
      authenticated?: boolean;
      user?: AuthUser | null;
    }>("/api/health");
    if (res.ok) {
      cachedStaticManifest = null;
      if (res.authRequired && !res.authenticated) {
        return {
          mode: "auth_required",
          authRequired: true,
          user: null,
        };
      }
      return {
        mode: "readwrite",
        authRequired: Boolean(res.authRequired),
        user: res.user ?? null,
      };
    }
  } catch {
    // Fall through to static manifest check
  }
  const manifest = await loadStaticManifest(true);
  return {
    mode: manifest ? "readonly" : "offline",
    authRequired: false,
    user: null,
  };
}

export async function detectRevisionBackendMode(): Promise<RevisionBackendMode> {
  const session = await detectRevisionSession();
  return session.mode;
}

export async function loginWithPassword(username: string, password: string): Promise<AuthUser> {
  const data = await requestJson<{ user: AuthUser }>("/api/auth/login", {
    method: "POST",
    body: JSON.stringify({ username, password }),
  });
  return data.user;
}

export async function loginWithMagicToken(token: string): Promise<AuthUser> {
  const data = await requestJson<{ user: AuthUser }>("/api/auth/magic", {
    method: "POST",
    body: JSON.stringify({ token }),
  });
  return data.user;
}

export async function logoutSession(): Promise<void> {
  await requestJson<{ ok: boolean }>("/api/auth/logout", { method: "POST" });
}

export async function changeOwnPassword(
  currentPassword: string,
  newPassword: string
): Promise<void> {
  await requestJson<{ ok: boolean }>("/api/auth/change-password", {
    method: "POST",
    body: JSON.stringify({ currentPassword, newPassword }),
  });
}

export async function fetchManagedUsers(): Promise<ManagedUserRecord[]> {
  const data = await requestJson<{ users: ManagedUserRecord[] }>("/api/auth/users");
  return data.users;
}

export async function createManagedUser(payload: {
  username: string;
  displayName: string;
  role: UserRole;
  password: string;
  isAdmin?: boolean;
}): Promise<ManagedUserRecord> {
  const data = await requestJson<{ user: ManagedUserRecord }>("/api/auth/users", {
    method: "POST",
    body: JSON.stringify(payload),
  });
  return data.user;
}

export async function updateManagedUser(
  userId: string,
  payload: {
    displayName?: string;
    role?: UserRole;
    active?: boolean;
    password?: string;
  }
): Promise<ManagedUserRecord> {
  const data = await requestJson<{ user: ManagedUserRecord }>(
    `/api/auth/users/${encodeURIComponent(userId)}`,
    {
      method: "PATCH",
      body: JSON.stringify(payload),
    }
  );
  return data.user;
}

export async function fetchMagicLinks(): Promise<MagicLinkRecord[]> {
  const data = await requestJson<{ magicLinks: MagicLinkRecord[] }>("/api/auth/magic-links");
  return data.magicLinks;
}

export async function createMagicLink(payload: {
  userId: string;
  label?: string;
  expiresInDays?: number;
  maxUses?: number | null;
}): Promise<MagicLinkRecord> {
  const data = await requestJson<{ magicLink: MagicLinkRecord }>("/api/auth/magic-links", {
    method: "POST",
    body: JSON.stringify(payload),
  });
  return data.magicLink;
}

export async function revokeMagicLink(linkId: string): Promise<{ revokedSessionsCount?: number }> {
  return requestJson<{ magicLink: MagicLinkRecord; revokedSessionsCount?: number }>(
    `/api/auth/magic-links/${encodeURIComponent(linkId)}`,
    { method: "DELETE" }
  );
}

export async function fetchSnapshots(
  docSlug: string,
  mode: RevisionBackendMode
): Promise<SnapshotRecord[]> {
  if (mode === "readonly") {
    const manifest = await loadStaticManifest();
    return (manifest?.snapshots ?? []).filter((s) => s.docSlug === docSlug);
  }
  if (mode === "offline" || mode === "auth_required") return [];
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
  reviewer?: string;
  includeDeleted?: boolean;
}): Promise<RevisionHighlightRecord[]> {
  if (params.mode === "readonly") {
    const manifest = await loadStaticManifest();
    return (manifest?.highlights ?? []).filter((h) => {
      if (h.docSlug !== params.docSlug) return false;
      if (!params.includeDeleted && h.deletedAt) return false;
      if (params.snapshotId && h.snapshotId !== params.snapshotId) return false;
      if (params.status && params.status !== "all" && h.status !== params.status) return false;
      if (params.reviewer && params.reviewer !== "all") {
        const target = params.reviewer.toLowerCase();
        const actor = (h.createdByName || h.reviewer || "").toLowerCase();
        if (actor !== target && (h.reviewer || "").toLowerCase() !== target) return false;
      }
      return true;
    });
  }
  if (params.mode === "offline" || params.mode === "auth_required") return [];
  const sp = new URLSearchParams({ doc: params.docSlug });
  if (params.snapshotId) sp.set("snapshotId", params.snapshotId);
  if (params.status && params.status !== "all") sp.set("status", params.status);
  if (params.reviewer && params.reviewer !== "all") sp.set("reviewer", params.reviewer);
  if (params.includeDeleted) sp.set("includeDeleted", "1");
  const data = await requestJson<{ highlights: RevisionHighlightRecord[] }>(
    `/api/highlights?${sp.toString()}`
  );
  return data.highlights;
}

export async function fetchTimeline(params: {
  docSlug: string;
  mode: RevisionBackendMode;
  reviewer?: string;
  limit?: number;
}): Promise<TimelineEntry[]> {
  if (params.mode === "readonly") {
    const manifest = await loadStaticManifest();
    if (!manifest) return [];
    const snaps = (manifest.snapshots ?? []).filter((s) => s.docSlug === params.docSlug);
    const snapEntries: TimelineEntry[] = snaps.map((s) => ({
      kind: "snapshot",
      id: `snap-${s.id}`,
      snapshotId: s.id,
      docSlug: s.docSlug,
      versionNumber: s.versionNumber ?? 1,
      versionTag: s.versionTag ?? `v${s.versionNumber ?? 1}`,
      parentSnapshotId: s.parentSnapshotId ?? null,
      label: s.label,
      changelog: s.changelog ?? "",
      gitCommit: s.gitCommit ?? null,
      sourceHash: s.sourceHash,
      sessionDate: s.sessionDate,
      actorName: s.createdByName || s.reviewer || "",
      counts: s.counts,
      createdAt: s.createdAt,
    }));
    const eventEntries: TimelineEntry[] = [];
    for (const h of manifest.highlights ?? []) {
      if (h.docSlug !== params.docSlug) continue;
      for (const ev of h.events ?? []) {
        const actor = ev.actorName || h.reviewer || "";
        if (params.reviewer && params.reviewer !== "all" && actor.toLowerCase() !== params.reviewer.toLowerCase()) {
          continue;
        }
        eventEntries.push({
          kind: "event",
          id: `ev-${ev.id}`,
          eventId: ev.id,
          eventType: ev.eventType,
          highlightId: h.id,
          docSlug: h.docSlug,
          page: h.page,
          sectionLabel: h.sectionLabel,
          quotedText: h.quotedText,
          category: h.category,
          color: h.color,
          fromStatus: ev.fromStatus,
          toStatus: ev.toStatus,
          note: ev.note,
          diff: ev.diff ?? null,
          snapshotId: ev.snapshotId ?? h.snapshotId,
          snapshotVersionTag: h.snapshot?.versionTag ?? null,
          sourceHash: ev.sourceHash ?? h.snapshot?.sourceHash ?? null,
          gitCommit: ev.gitCommit ?? h.snapshot?.gitCommit ?? null,
          actorName: actor,
          actorRole: ev.actorRole,
          highlightDeleted: Boolean(h.deletedAt),
          createdAt: ev.createdAt,
        });
      }
    }
    return [...snapEntries, ...eventEntries].sort((a, b) => b.createdAt.localeCompare(a.createdAt));
  }
  if (params.mode === "offline" || params.mode === "auth_required") return [];
  const sp = new URLSearchParams({ doc: params.docSlug });
  if (params.reviewer && params.reviewer !== "all") sp.set("reviewer", params.reviewer);
  if (params.limit) sp.set("limit", String(params.limit));
  const data = await requestJson<{ entries: TimelineEntry[] }>(`/api/timeline?${sp.toString()}`);
  return data.entries;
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
): Promise<{ deletedId: string; softDeleted?: boolean; prunedSnapshot: boolean }> {
  return requestJson<{ deletedId: string; softDeleted?: boolean; prunedSnapshot: boolean }>(
    `/api/highlights/${encodeURIComponent(highlightId)}`,
    { method: "DELETE" }
  );
}

export async function addHighlightComment(
  highlightId: string,
  note: string,
  activeSourceHash?: string
): Promise<RevisionHighlightRecord> {
  const data = await requestJson<{ highlight: RevisionHighlightRecord }>(
    `/api/highlights/${encodeURIComponent(highlightId)}/comments`,
    {
      method: "POST",
      body: JSON.stringify({ note, activeSourceHash }),
    }
  );
  return data.highlight;
}

export async function restoreHighlight(highlightId: string): Promise<RevisionHighlightRecord> {
  const data = await requestJson<{ highlight: RevisionHighlightRecord }>(
    `/api/highlights/${encodeURIComponent(highlightId)}/restore`,
    {
      method: "POST",
      body: JSON.stringify({}),
    }
  );
  return data.highlight;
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

  if (mode === "auth_required") {
    throw new AuthRequiredError();
  }
  if (mode === "offline") {
    throw new ApiUnavailableError();
  }

  const sp = new URLSearchParams({ doc: docSlug, format: "markdown" });
  if (status && status !== "all") sp.set("status", status);
  let res: Response;
  try {
    res = await fetch(`/api/highlights/export?${sp.toString()}`, {
      credentials: "same-origin",
      headers: {
        "X-Requested-With": "sekeripsi-web",
      },
    });
  } catch {
    throw new ApiUnavailableError();
  }
  if (res.status === 401) {
    throw new AuthRequiredError();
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
