import React, { useMemo, useState } from "react";
import { getCategoryShortLabel, getStatusLabel, STATUS_OPTIONS } from "../constants/revisions";
import type {
  RevisionBackendMode,
  RevisionEventType,
  RevisionHighlightRecord,
  RevisionStatus,
  SnapshotRecord,
  TimelineEntry,
} from "../types";

interface RevisionPanelProps {
  highlights: RevisionHighlightRecord[];
  snapshots: SnapshotRecord[];
  timelineEntries: TimelineEntry[];
  activeHighlightId: string | null;
  revisionMode: RevisionBackendMode;
  loading: boolean;
  includeDeleted: boolean;
  onToggleIncludeDeleted: (next: boolean) => void;
  onJumpToHighlight: (item: RevisionHighlightRecord) => void;
  onSwitchSnapshot: (snapshotId: string | null) => void;
  onUpdateHighlight: (
    id: string,
    payload: { status?: RevisionStatus; resolutionNote?: string; comment?: string }
  ) => Promise<void>;
  onAddComment: (highlightId: string, note: string) => Promise<void>;
  onDeleteHighlight: (id: string) => Promise<void>;
  onRestoreHighlight: (id: string) => Promise<void>;
  onExportMarkdown: () => Promise<void>;
  onRequestLogin?: () => void;
  onClose: () => void;
}

const EVENT_TYPE_LABELS: Record<RevisionEventType, string> = {
  created: "Dibuat",
  commented: "Balasan",
  edited: "Diedit",
  status_changed: "Status",
  resolved: "Selesai",
  reopened: "Dibuka Kembali",
  deleted: "Dihapus",
  restored: "Dipulihkan",
};

const DIFF_FIELD_LABELS: Record<string, string> = {
  comment: "Catatan",
  resolutionNote: "Tindakan revisi",
  category: "Kategori",
  color: "Warna",
  reviewer: "Reviewer",
};

function formatDateTimeShort(iso: string): string {
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return iso;
  return d.toLocaleString("id-ID", {
    day: "2-digit",
    month: "short",
    year: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  });
}

function getActorRoleLabel(role?: string): string {
  if (role === "supervisor") return "Dosen";
  if (role === "student") return "Mahasiswa";
  return "";
}

export const RevisionPanel: React.FC<RevisionPanelProps> = ({
  highlights,
  snapshots,
  timelineEntries,
  activeHighlightId,
  revisionMode,
  loading,
  includeDeleted,
  onToggleIncludeDeleted,
  onJumpToHighlight,
  onSwitchSnapshot,
  onUpdateHighlight,
  onAddComment,
  onDeleteHighlight,
  onRestoreHighlight,
  onExportMarkdown,
  onRequestLogin,
  onClose,
}) => {
  const canView = revisionMode !== "offline" && revisionMode !== "auth_required";
  const canEdit = revisionMode === "readwrite";

  const [panelTab, setPanelTab] = useState<"list" | "timeline">("list");
  const [statusFilter, setStatusFilter] = useState<RevisionStatus | "all">("all");
  const [snapshotFilter, setSnapshotFilter] = useState<string>("all");
  const [reviewerFilter, setReviewerFilter] = useState<string>("all");

  const [editingId, setEditingId] = useState<string | null>(null);
  const [draftNote, setDraftNote] = useState<string>("");
  const [draftStatus, setDraftStatus] = useState<RevisionStatus>("resolved");
  const [expandedHistoryIds, setExpandedHistoryIds] = useState<Record<string, boolean>>({});
  const [replyDrafts, setReplyDrafts] = useState<Record<string, string>>({});
  const [confirmDeleteId, setConfirmDeleteId] = useState<string | null>(null);
  const [busyId, setBusyId] = useState<string | null>(null);
  const [actionError, setActionError] = useState<string | null>(null);
  const [exportState, setExportState] = useState<string | null>(null);

  const reviewerOptions = useMemo(() => {
    const names = new Set<string>();
    for (const h of highlights) {
      if (h.createdByName?.trim()) names.add(h.createdByName.trim());
      if (h.reviewer?.trim()) names.add(h.reviewer.trim());
      for (const ev of h.events) {
        if (ev.actorName?.trim()) names.add(ev.actorName.trim());
      }
    }
    for (const entry of timelineEntries) {
      if (entry.kind === "event" && entry.actorName?.trim()) {
        names.add(entry.actorName.trim());
      }
    }
    return Array.from(names).sort((a, b) => a.localeCompare(b, "id"));
  }, [highlights, timelineEntries]);

  const counts = useMemo(() => {
    const res = { open: 0, in_progress: 0, resolved: 0, wont_fix: 0, deleted: 0 };
    for (const h of highlights) {
      if (h.deletedAt) {
        res.deleted += 1;
      } else {
        res[h.status] += 1;
      }
    }
    return res;
  }, [highlights]);

  const filtered = useMemo(() => {
    return highlights.filter((h) => {
      if (!includeDeleted && h.deletedAt) return false;
      if (statusFilter !== "all" && h.status !== statusFilter) return false;
      if (snapshotFilter !== "all" && h.snapshotId !== snapshotFilter) return false;
      if (reviewerFilter !== "all") {
        const target = reviewerFilter.toLowerCase();
        const creator = (h.createdByName || "").toLowerCase();
        const rev = (h.reviewer || "").toLowerCase();
        if (creator !== target && rev !== target) return false;
      }
      return true;
    });
  }, [highlights, includeDeleted, statusFilter, snapshotFilter, reviewerFilter]);

  const filteredTimeline = useMemo(() => {
    if (reviewerFilter === "all") return timelineEntries;
    const target = reviewerFilter.toLowerCase();
    return timelineEntries.filter((entry) => {
      if (entry.kind === "snapshot") return true;
      return (entry.actorName || "").toLowerCase() === target;
    });
  }, [timelineEntries, reviewerFilter]);

  const highlightsById = useMemo(() => {
    const map = new Map<string, RevisionHighlightRecord>();
    for (const h of highlights) {
      map.set(h.id, h);
    }
    return map;
  }, [highlights]);

  const toggleHistory = (id: string) => {
    setExpandedHistoryIds((prev) => ({ ...prev, [id]: !prev[id] }));
  };

  const startResolveEdit = (item: RevisionHighlightRecord) => {
    setActionError(null);
    setEditingId(item.id);
    setDraftStatus(item.status === "open" ? "resolved" : item.status);
    setDraftNote(item.resolutionNote);
  };

  const handleSaveUpdate = async (id: string) => {
    setBusyId(id);
    setActionError(null);
    try {
      await onUpdateHighlight(id, { status: draftStatus, resolutionNote: draftNote });
      setEditingId(null);
    } catch (err) {
      setActionError(err instanceof Error ? err.message : "Gagal menyimpan perubahan revisi.");
    } finally {
      setBusyId(null);
    }
  };

  const handleQuickStatus = async (item: RevisionHighlightRecord, nextStatus: RevisionStatus) => {
    setBusyId(item.id);
    setActionError(null);
    try {
      await onUpdateHighlight(item.id, { status: nextStatus });
    } catch (err) {
      setActionError(err instanceof Error ? err.message : "Gagal memperbarui status.");
    } finally {
      setBusyId(null);
    }
  };

  const handleReplySubmit = async (e: React.FormEvent, highlightId: string) => {
    e.preventDefault();
    const text = (replyDrafts[highlightId] || "").trim();
    if (!text) return;
    setBusyId(highlightId);
    setActionError(null);
    try {
      await onAddComment(highlightId, text);
      setReplyDrafts((prev) => ({ ...prev, [highlightId]: "" }));
    } catch (err) {
      setActionError(err instanceof Error ? err.message : "Gagal mengirim balasan.");
    } finally {
      setBusyId(null);
    }
  };

  const handleDelete = async (id: string) => {
    setBusyId(id);
    setActionError(null);
    try {
      await onDeleteHighlight(id);
      setConfirmDeleteId(null);
    } catch (err) {
      setActionError(err instanceof Error ? err.message : "Gagal menghapus catatan.");
    } finally {
      setBusyId(null);
    }
  };

  const handleRestore = async (id: string) => {
    setBusyId(id);
    setActionError(null);
    try {
      await onRestoreHighlight(id);
    } catch (err) {
      setActionError(err instanceof Error ? err.message : "Gagal memulihkan catatan.");
    } finally {
      setBusyId(null);
    }
  };

  const handleExport = async () => {
    setExportState("Mengekspor...");
    try {
      await onExportMarkdown();
      setExportState("Disalin & diunduh");
      setTimeout(() => setExportState(null), 2500);
    } catch {
      setExportState("Gagal ekspor");
      setTimeout(() => setExportState(null), 2500);
    }
  };

  return (
    <>
      <div className="evidence-backdrop" onClick={onClose} aria-hidden="true" />
      <aside
        className="revision-panel"
        role="region"
        aria-label="Daftar Highlight dan Riwayat Revisi Dospem"
      >
        <div className="revision-panel-header">
          <div className="revision-panel-top">
            <h2 className="revision-panel-title">Catatan Revisi Dospem</h2>
            <div className="snapshot-banner-actions">
              {canView && highlights.length > 0 && (
                <button
                  type="button"
                  className="pdf-ctrl-btn"
                  onClick={handleExport}
                >
                  {exportState ?? "Export .md"}
                </button>
              )}
              <button
                type="button"
                className="toolbar-btn"
                onClick={onClose}
                aria-label="Tutup panel revisi"
              >
                Tutup
              </button>
            </div>
          </div>

          {canView && (
            <div className="revision-panel-tabs" role="tablist" aria-label="Mode tampilan riwayat revisi">
              <button
                type="button"
                role="tab"
                aria-selected={panelTab === "list"}
                className={`modal-tab-btn${panelTab === "list" ? " is-active" : ""}`}
                onClick={() => setPanelTab("list")}
              >
                Daftar Revisi ({filtered.length})
              </button>
              <button
                type="button"
                role="tab"
                aria-selected={panelTab === "timeline"}
                className={`modal-tab-btn${panelTab === "timeline" ? " is-active" : ""}`}
                onClick={() => setPanelTab("timeline")}
              >
                Linimasa Versi ({snapshots.length})
              </button>
            </div>
          )}

          <div className="revision-summary-pills">
            <span className="rev-badge status-open">Open: {counts.open}</span>
            <span className="rev-badge status-in_progress">Proses: {counts.in_progress}</span>
            <span className="rev-badge status-resolved">Selesai: {counts.resolved}</span>
            {counts.deleted > 0 && (
              <span className="rev-badge status-wont_fix">Dihapus: {counts.deleted}</span>
            )}
            {revisionMode === "readonly" && (
              <span className="rev-badge status-wont_fix">Mode Baca (Statis)</span>
            )}
          </div>

          {canView && panelTab === "list" && (
            <>
              <div className="revision-filters revision-filters-3">
                <select
                  className="revision-select"
                  aria-label="Filter status revisi"
                  value={statusFilter}
                  onChange={(e) => setStatusFilter(e.target.value as RevisionStatus | "all")}
                >
                  <option value="all">Semua Status ({highlights.filter((h) => includeDeleted || !h.deletedAt).length})</option>
                  {STATUS_OPTIONS.map((opt) => (
                    <option key={opt.value} value={opt.value}>
                      {opt.label}
                    </option>
                  ))}
                </select>

                <select
                  className="revision-select"
                  aria-label="Filter versi snapshot"
                  value={snapshotFilter}
                  onChange={(e) => setSnapshotFilter(e.target.value)}
                >
                  <option value="all">Semua Versi ({snapshots.length})</option>
                  {snapshots.map((s) => (
                    <option key={s.id} value={s.id}>
                      {s.versionTag ? `${s.versionTag} | ` : ""}{s.label || s.id}
                    </option>
                  ))}
                </select>

                <select
                  className="revision-select"
                  aria-label="Filter reviewer"
                  value={reviewerFilter}
                  onChange={(e) => setReviewerFilter(e.target.value)}
                >
                  <option value="all">Semua Reviewer</option>
                  {reviewerOptions.map((name) => (
                    <option key={name} value={name}>
                      {name}
                    </option>
                  ))}
                </select>
              </div>

              <label className="revision-filter-toggle">
                <input
                  type="checkbox"
                  checked={includeDeleted}
                  onChange={(e) => onToggleIncludeDeleted(e.target.checked)}
                />
                <span>Tampilkan catatan yang dihapus (soft-delete)</span>
              </label>
            </>
          )}

          {canView && panelTab === "timeline" && (
            <div className="revision-field">
              <select
                className="revision-select"
                aria-label="Filter linimasa per reviewer"
                value={reviewerFilter}
                onChange={(e) => setReviewerFilter(e.target.value)}
              >
                <option value="all">Semua Reviewer &amp; Versi Naskah</option>
                {reviewerOptions.map((name) => (
                  <option key={name} value={name}>
                    Aktivitas: {name}
                  </option>
                ))}
              </select>
            </div>
          )}

          {actionError && (
            <div className="revision-error-inline" role="alert">
              {actionError}
            </div>
          )}
        </div>

        <div className="revision-list-scroll">
          {revisionMode === "auth_required" ? (
            <div className="state-card" role="status">
              <p className="state-title">Catatan revisi bersifat privat</p>
              <p className="state-desc">
                Masuk menggunakan akun mahasiswa atau tautan dosen pembimbing untuk melihat, menyorot, dan memperbarui status revisi.
              </p>
              {onRequestLogin && (
                <button
                  type="button"
                  className="revision-primary-btn"
                  onClick={onRequestLogin}
                >
                  Masuk Revisi
                </button>
              )}
            </div>
          ) : !canView ? (
            <div className="state-card" role="status">
              <p className="state-title">Server revisi lokal tidak aktif</p>
              <p className="state-desc">
                Jalankan web melalui npm run dev di folder web/ untuk menambah atau mengubah catatan revisi SQLite.
              </p>
            </div>
          ) : loading ? (
            <div className="state-card" role="status">
              <p className="state-title">Memuat riwayat revisi...</p>
            </div>
          ) : panelTab === "timeline" ? (
            filteredTimeline.length === 0 ? (
              <div className="state-card" role="status">
                <p className="state-title">Belum ada linimasa versi</p>
                <p className="state-desc">
                  Versi snapshot dan log aktivitas reviewer akan muncul di sini secara kronologis.
                </p>
              </div>
            ) : (
              <div className="revision-timeline-list" role="tabpanel">
                {filteredTimeline.map((entry) => {
                  if (entry.kind === "snapshot") {
                    return (
                      <article key={entry.id} className="timeline-milestone-card">
                        <div className="revision-card-badges">
                          <span className="rev-badge status-in_progress">
                            {entry.versionTag}
                          </span>
                          {entry.gitCommit && (
                            <span className="rev-badge status-wont_fix">
                              #{entry.gitCommit}
                            </span>
                          )}
                          <span className="rev-badge status-open">
                            Open: {entry.counts.open}
                          </span>
                          <span className="rev-badge status-resolved">
                            Selesai: {entry.counts.resolved}
                          </span>
                        </div>
                        <div className="access-item-title">{entry.label || entry.snapshotId}</div>
                        {entry.changelog && (
                          <p className="revision-card-comment">{entry.changelog}</p>
                        )}
                        <div className="revision-card-meta">
                          {formatDateTimeShort(entry.createdAt)} | Hash #{entry.sourceHash.slice(0, 8)}
                          {entry.actorName ? ` | Oleh: ${entry.actorName}` : ""}
                        </div>
                        <div className="revision-card-actions">
                          <button
                            type="button"
                            className="pdf-ctrl-btn"
                            onClick={() => onSwitchSnapshot(entry.snapshotId)}
                          >
                            Buka Versi {entry.versionTag}
                          </button>
                        </div>
                      </article>
                    );
                  }

                  const targetHl = highlightsById.get(entry.highlightId);
                  const roleLabel = getActorRoleLabel(entry.actorRole);
                  return (
                    <article
                      key={entry.id}
                      className={`timeline-event-card${entry.highlightDeleted ? " is-deleted" : ""}`}
                    >
                      <div className="revision-card-badges">
                        <span className="rev-badge status-wont_fix">
                          {EVENT_TYPE_LABELS[entry.eventType] ?? entry.eventType}
                        </span>
                        {entry.snapshotVersionTag && (
                          <span className="rev-badge status-in_progress">
                            {entry.snapshotVersionTag}
                          </span>
                        )}
                        {entry.actorName && (
                          <span className={`rev-badge color-${entry.color}`}>
                            {entry.actorName}{roleLabel ? ` (${roleLabel})` : ""}
                          </span>
                        )}
                      </div>

                      <div className="revision-card-meta">
                        Hal. {entry.page}
                        {entry.sectionLabel ? ` | ${entry.sectionLabel}` : ""}
                        {entry.fromStatus && entry.toStatus && entry.fromStatus !== entry.toStatus
                          ? ` | ${getStatusLabel(entry.fromStatus)} -> ${getStatusLabel(entry.toStatus)}`
                          : ""}
                        {entry.gitCommit ? ` | #${entry.gitCommit}` : ""}
                      </div>

                      {entry.note && <p className="revision-card-comment">{entry.note}</p>}

                      {entry.diff && Object.keys(entry.diff).length > 0 && (
                        <div className="revision-diff-box">
                          {Object.entries(entry.diff).map(([field, change]) => (
                            <div key={field}>
                              <strong>{DIFF_FIELD_LABELS[field] ?? field}:</strong>{" "}
                              <span className="diff-old">{change.from || "(kosong)"}</span>{" "}
                              -&gt;{" "}
                              <span className="diff-new">{change.to || "(kosong)"}</span>
                            </div>
                          ))}
                        </div>
                      )}

                      <div className="revision-card-actions">
                        <span className="revision-card-meta">{formatDateTimeShort(entry.createdAt)}</span>
                        {targetHl ? (
                          <button
                            type="button"
                            className="pdf-ctrl-btn"
                            onClick={() => {
                              setPanelTab("list");
                              onJumpToHighlight(targetHl);
                            }}
                          >
                            Lompat ke Catatan
                          </button>
                        ) : entry.snapshotId ? (
                          <button
                            type="button"
                            className="pdf-ctrl-btn"
                            onClick={() => onSwitchSnapshot(entry.snapshotId ?? null)}
                          >
                            Buka Versi
                          </button>
                        ) : null}
                      </div>
                    </article>
                  );
                })}
              </div>
            )
          ) : filtered.length === 0 ? (
            <div className="state-card" role="status">
              <p className="state-title">Belum ada catatan revisi yang cocok</p>
              <p className="state-desc">
                Blok teks pada PDF atau gunakan alat Kotak Area untuk menyorot masukan dari dosen pembimbing.
              </p>
            </div>
          ) : (
            filtered.map((item) => {
              const isActive = activeHighlightId === item.id;
              const isEditing = editingId === item.id;
              const showHistory = Boolean(expandedHistoryIds[item.id]);
              const isBusy = busyId === item.id;
              const isDeleted = Boolean(item.deletedAt);
              const canReopen =
                canEdit && !isDeleted && (item.status === "resolved" || item.status === "wont_fix");

              return (
                <article
                  key={item.id}
                  className={`revision-card${isActive ? " is-active" : ""}${isDeleted ? " is-deleted" : ""}`}
                >
                  <div className="revision-card-badges">
                    <span className={`rev-badge status-${item.status}`}>
                      {getStatusLabel(item.status)}
                    </span>
                    <span className={`rev-badge color-${item.color}`}>
                      {getCategoryShortLabel(item.category)}
                    </span>
                    {item.snapshot?.versionTag && (
                      <span className="rev-badge status-in_progress">
                        {item.snapshot.versionTag}
                      </span>
                    )}
                    {(item.createdByName || item.reviewer) && (
                      <span className="rev-badge status-wont_fix">
                        {item.createdByName || item.reviewer}
                      </span>
                    )}
                    {isDeleted && (
                      <span className="rev-badge status-open">
                        Dihapus{item.deletedByName ? ` (${item.deletedByName})` : ""}
                      </span>
                    )}
                  </div>

                  <div className="revision-card-meta">
                    Hal. {item.page}
                    {item.sectionLabel ? ` | ${item.sectionLabel}` : ""}
                    {item.snapshot
                      ? ` | ${item.snapshot.label} (#${item.snapshot.sourceHash.slice(0, 8)})`
                      : ""}
                  </div>

                  {item.quotedText && (
                    <blockquote className="revision-card-quote">
                      &ldquo;{item.quotedText}&rdquo;
                    </blockquote>
                  )}

                  <p className="revision-card-comment">{item.comment}</p>

                  {item.resolutionNote && (
                    <div className="revision-card-meta">
                      <strong>Tindakan revisi:</strong> {item.resolutionNote}
                    </div>
                  )}

                  {item.status === "resolved" && (item.resolvedSnapshotVersionTag || item.resolvedGitCommit) && (
                    <div className="revision-resolved-link">
                      <span>
                        Diselesaikan di {item.resolvedSnapshotVersionTag || "versi terbaru"}
                        {item.resolvedGitCommit ? ` (#${item.resolvedGitCommit})` : ""}
                      </span>
                      {item.resolvedSnapshotId && (
                        <button
                          type="button"
                          className="pdf-ctrl-btn"
                          onClick={() => onSwitchSnapshot(item.resolvedSnapshotId ?? null)}
                        >
                          Lihat Versi Perbaikan
                        </button>
                      )}
                    </div>
                  )}

                  <div className="revision-card-actions">
                    <button
                      type="button"
                      className="pdf-ctrl-btn"
                      onClick={() => onJumpToHighlight(item)}
                    >
                      Buka Snapshot
                    </button>

                    {canEdit && !isDeleted && (
                      <>
                        <select
                          className="revision-select"
                          style={{ width: "auto", minHeight: "36px", padding: "4px 8px", fontSize: "0.78rem" }}
                          aria-label={`Ubah status revisi halaman ${item.page}`}
                          value={item.status}
                          disabled={isBusy}
                          onChange={(e) => void handleQuickStatus(item, e.target.value as RevisionStatus)}
                        >
                          {STATUS_OPTIONS.map((opt) => (
                            <option key={opt.value} value={opt.value}>
                              {opt.label}
                            </option>
                          ))}
                        </select>

                        <button
                          type="button"
                          className="pdf-ctrl-btn"
                          onClick={() => (isEditing ? setEditingId(null) : startResolveEdit(item))}
                        >
                          {isEditing ? "Tutup Form" : "Catat Revisi"}
                        </button>

                        {canReopen && (
                          <button
                            type="button"
                            className="pdf-ctrl-btn"
                            disabled={isBusy}
                            onClick={() => void handleQuickStatus(item, "open")}
                          >
                            Buka Kembali
                          </button>
                        )}
                      </>
                    )}

                    <button
                      type="button"
                      className="pdf-ctrl-btn"
                      onClick={() => toggleHistory(item.id)}
                      aria-expanded={showHistory}
                    >
                      Riwayat ({item.events.length})
                    </button>

                    {canEdit && !isDeleted && (item.canDelete ?? true) && (
                      confirmDeleteId === item.id ? (
                        <>
                          <button
                            type="button"
                            className="pdf-ctrl-btn"
                            disabled={isBusy}
                            onClick={() => void handleDelete(item.id)}
                          >
                            Ya, Hapus
                          </button>
                          <button
                            type="button"
                            className="pdf-ctrl-btn"
                            onClick={() => setConfirmDeleteId(null)}
                          >
                            Batal
                          </button>
                        </>
                      ) : (
                        <button
                          type="button"
                          className="pdf-ctrl-btn"
                          onClick={() => setConfirmDeleteId(item.id)}
                        >
                          Hapus
                        </button>
                      )
                    )}

                    {canEdit && isDeleted && (item.canRestore ?? item.canDelete ?? true) && (
                      <button
                        type="button"
                        className="pdf-ctrl-btn"
                        disabled={isBusy}
                        onClick={() => void handleRestore(item.id)}
                      >
                        Pulihkan
                      </button>
                    )}
                  </div>

                  {canEdit && !isDeleted && isEditing && (
                    <div className="revision-field">
                      <select
                        className="revision-select"
                        aria-label="Status penyelesaian"
                        value={draftStatus}
                        onChange={(e) => setDraftStatus(e.target.value as RevisionStatus)}
                      >
                        {STATUS_OPTIONS.map((opt) => (
                          <option key={opt.value} value={opt.value}>
                            {opt.label}
                          </option>
                        ))}
                      </select>
                      <textarea
                        className="revision-textarea"
                        style={{ minHeight: "68px" }}
                        value={draftNote}
                        onChange={(e) => setDraftNote(e.target.value)}
                        placeholder="Catatan perbaikan yang sudah dikerjakan..."
                      />
                      <button
                        type="button"
                        className="revision-primary-btn"
                        disabled={isBusy}
                        onClick={() => void handleSaveUpdate(item.id)}
                      >
                        {isBusy ? "Menyimpan..." : "Simpan Status & Catatan"}
                      </button>
                    </div>
                  )}

                  {showHistory && (
                    <div className="revision-history-block">
                      {item.events.length > 0 && (
                        <ul className="revision-history-list" aria-label="Riwayat perubahan revisi">
                          {item.events.map((ev) => (
                            <li key={ev.id}>
                              <div>
                                <strong>{EVENT_TYPE_LABELS[ev.eventType] ?? ev.eventType}</strong>
                                {ev.fromStatus && ev.toStatus && ev.fromStatus !== ev.toStatus
                                  ? ` (${getStatusLabel(ev.fromStatus)} -> ${getStatusLabel(ev.toStatus)})`
                                  : ""}
                                {ev.gitCommit ? ` | #${ev.gitCommit}` : ev.sourceHash ? ` | #${ev.sourceHash.slice(0, 8)}` : ""}
                                {ev.actorName ? ` | ${ev.actorName}` : ""}
                              </div>
                              {ev.note && <div>{ev.note}</div>}
                              {ev.diff && Object.keys(ev.diff).length > 0 && (
                                <div className="revision-diff-box">
                                  {Object.entries(ev.diff).map(([field, change]) => (
                                    <div key={field}>
                                      <strong>{DIFF_FIELD_LABELS[field] ?? field}:</strong>{" "}
                                      <span className="diff-old">{change.from || "(kosong)"}</span>{" "}
                                      -&gt;{" "}
                                      <span className="diff-new">{change.to || "(kosong)"}</span>
                                    </div>
                                  ))}
                                </div>
                              )}
                              <div className="revision-card-meta">{formatDateTimeShort(ev.createdAt)}</div>
                            </li>
                          ))}
                        </ul>
                      )}

                      {canEdit && !isDeleted && (
                        <form
                          className="revision-reply-form"
                          onSubmit={(e) => void handleReplySubmit(e, item.id)}
                        >
                          <input
                            type="text"
                            className="revision-input"
                            aria-label={`Tambah balasan pada catatan halaman ${item.page}`}
                            value={replyDrafts[item.id] ?? ""}
                            onChange={(e) =>
                              setReplyDrafts((prev) => ({ ...prev, [item.id]: e.target.value }))
                            }
                            placeholder="Tambah balasan atau catatan verifikasi..."
                            disabled={isBusy}
                          />
                          <button
                            type="submit"
                            className="pdf-ctrl-btn"
                            disabled={isBusy || !(replyDrafts[item.id] || "").trim()}
                          >
                            Kirim Balasan
                          </button>
                        </form>
                      )}
                    </div>
                  )}
                </article>
              );
            })
          )}
        </div>
      </aside>
    </>
  );
};
