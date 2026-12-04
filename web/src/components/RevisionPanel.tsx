import React, { useMemo, useState } from "react";
import { getCategoryShortLabel, getStatusLabel, STATUS_OPTIONS } from "../constants/revisions";
import type {
  RevisionBackendMode,
  RevisionHighlightRecord,
  RevisionStatus,
  SnapshotRecord,
} from "../types";

interface RevisionPanelProps {
  highlights: RevisionHighlightRecord[];
  snapshots: SnapshotRecord[];
  activeHighlightId: string | null;
  revisionMode: RevisionBackendMode;
  loading: boolean;
  onJumpToHighlight: (item: RevisionHighlightRecord) => void;
  onUpdateHighlight: (
    id: string,
    payload: { status?: RevisionStatus; resolutionNote?: string; comment?: string }
  ) => Promise<void>;
  onDeleteHighlight: (id: string) => Promise<void>;
  onExportMarkdown: () => Promise<void>;
  onClose: () => void;
}

export const RevisionPanel: React.FC<RevisionPanelProps> = ({
  highlights,
  snapshots,
  activeHighlightId,
  revisionMode,
  loading,
  onJumpToHighlight,
  onUpdateHighlight,
  onDeleteHighlight,
  onExportMarkdown,
  onClose,
}) => {
  const canView = revisionMode !== "offline";
  const canEdit = revisionMode === "readwrite";
  const [statusFilter, setStatusFilter] = useState<RevisionStatus | "all">("all");
  const [snapshotFilter, setSnapshotFilter] = useState<string>("all");
  const [editingId, setEditingId] = useState<string | null>(null);
  const [draftNote, setDraftNote] = useState<string>("");
  const [draftStatus, setDraftStatus] = useState<RevisionStatus>("resolved");
  const [expandedHistoryIds, setExpandedHistoryIds] = useState<Record<string, boolean>>({});
  const [confirmDeleteId, setConfirmDeleteId] = useState<string | null>(null);
  const [busyId, setBusyId] = useState<string | null>(null);
  const [exportState, setExportState] = useState<string | null>(null);

  const counts = useMemo(() => {
    const res = { open: 0, in_progress: 0, resolved: 0, wont_fix: 0 };
    for (const h of highlights) {
      res[h.status] += 1;
    }
    return res;
  }, [highlights]);

  const filtered = useMemo(() => {
    return highlights.filter((h) => {
      if (statusFilter !== "all" && h.status !== statusFilter) return false;
      if (snapshotFilter !== "all" && h.snapshotId !== snapshotFilter) return false;
      return true;
    });
  }, [highlights, statusFilter, snapshotFilter]);

  const toggleHistory = (id: string) => {
    setExpandedHistoryIds((prev) => ({ ...prev, [id]: !prev[id] }));
  };

  const startResolveEdit = (item: RevisionHighlightRecord) => {
    setEditingId(item.id);
    setDraftStatus(item.status === "open" ? "resolved" : item.status);
    setDraftNote(item.resolutionNote);
  };

  const handleSaveUpdate = async (id: string) => {
    setBusyId(id);
    try {
      await onUpdateHighlight(id, { status: draftStatus, resolutionNote: draftNote });
      setEditingId(null);
    } finally {
      setBusyId(null);
    }
  };

  const handleQuickStatus = async (item: RevisionHighlightRecord, nextStatus: RevisionStatus) => {
    setBusyId(item.id);
    try {
      await onUpdateHighlight(item.id, { status: nextStatus });
    } finally {
      setBusyId(null);
    }
  };

  const handleDelete = async (id: string) => {
    setBusyId(id);
    try {
      await onDeleteHighlight(id);
      setConfirmDeleteId(null);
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

          <div className="revision-summary-pills">
            <span className="rev-badge status-open">Open: {counts.open}</span>
            <span className="rev-badge status-in_progress">Proses: {counts.in_progress}</span>
            <span className="rev-badge status-resolved">Selesai: {counts.resolved}</span>
            {revisionMode === "readonly" && (
              <span className="rev-badge status-wont_fix">Mode Baca (Statis)</span>
            )}
          </div>

          <div className="revision-filters">
            <select
              className="revision-select"
              aria-label="Filter status revisi"
              value={statusFilter}
              onChange={(e) => setStatusFilter(e.target.value as RevisionStatus | "all")}
            >
              <option value="all">Semua Status ({highlights.length})</option>
              {STATUS_OPTIONS.map((opt) => (
                <option key={opt.value} value={opt.value}>
                  {opt.label}
                </option>
              ))}
            </select>

            <select
              className="revision-select"
              aria-label="Filter sesi snapshot"
              value={snapshotFilter}
              onChange={(e) => setSnapshotFilter(e.target.value)}
            >
              <option value="all">Semua Snapshot ({snapshots.length})</option>
              {snapshots.map((s) => (
                <option key={s.id} value={s.id}>
                  {s.label || s.id} ({s.sessionDate})
                </option>
              ))}
            </select>
          </div>
        </div>

        <div className="revision-list-scroll">
          {!canView ? (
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
          ) : filtered.length === 0 ? (
            <div className="state-card" role="status">
              <p className="state-title">Belum ada catatan revisi</p>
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

              return (
                <article
                  key={item.id}
                  className={`revision-card${isActive ? " is-active" : ""}`}
                >
                  <div className="revision-card-badges">
                    <span className={`rev-badge status-${item.status}`}>
                      {getStatusLabel(item.status)}
                    </span>
                    <span className={`rev-badge color-${item.color}`}>
                      {getCategoryShortLabel(item.category)}
                    </span>
                    {item.reviewer && (
                      <span className="rev-badge status-wont_fix">{item.reviewer}</span>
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

                  <div className="revision-card-actions">
                    <button
                      type="button"
                      className="pdf-ctrl-btn"
                      onClick={() => onJumpToHighlight(item)}
                    >
                      Buka Snapshot
                    </button>

                    {canEdit && (
                      <>
                        <select
                          className="revision-select"
                          style={{ width: "auto", minHeight: "36px", padding: "4px 8px", fontSize: "0.78rem" }}
                          aria-label={`Ubah status revisi halaman ${item.page}`}
                          value={item.status}
                          disabled={isBusy}
                          onChange={(e) => handleQuickStatus(item, e.target.value as RevisionStatus)}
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

                    {canEdit && (
                      confirmDeleteId === item.id ? (
                        <>
                          <button
                            type="button"
                            className="pdf-ctrl-btn"
                            disabled={isBusy}
                            onClick={() => handleDelete(item.id)}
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
                  </div>

                  {canEdit && isEditing && (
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
                        onClick={() => handleSaveUpdate(item.id)}
                      >
                        {isBusy ? "Menyimpan..." : "Simpan Status & Catatan"}
                      </button>
                    </div>
                  )}

                  {showHistory && item.events.length > 0 && (
                    <ul className="revision-history-list" aria-label="Riwayat perubahan revisi">
                      {item.events.map((ev) => (
                        <li key={ev.id}>
                          <strong>{ev.eventType}</strong>
                          {ev.toStatus ? ` -> ${getStatusLabel(ev.toStatus)}` : ""}
                          {ev.sourceHash ? ` (#${ev.sourceHash.slice(0, 8)})` : ""}
                          <div>{ev.note}</div>
                          <div className="revision-card-meta">{ev.createdAt}</div>
                        </li>
                      ))}
                    </ul>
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
