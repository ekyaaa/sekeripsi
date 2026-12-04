import React, { useEffect, useRef, useState } from "react";
import {
  CATEGORY_OPTIONS,
  COLOR_OPTIONS,
  REVIEWER_PRESETS,
} from "../constants/revisions";
import type {
  HighlightCategory,
  HighlightColor,
  PendingHighlightDraft,
} from "../types";

interface HighlightComposerProps {
  draft: PendingHighlightDraft;
  hasExistingSnapshotForBuild: boolean;
  defaultReviewer: string;
  defaultSnapshotLabel: string;
  submitting: boolean;
  errorMsg: string | null;
  onSubmit: (values: {
    category: HighlightCategory;
    color: HighlightColor;
    reviewer: string;
    snapshotLabel: string;
    comment: string;
  }) => void;
  onCancel: () => void;
}

export const HighlightComposer: React.FC<HighlightComposerProps> = ({
  draft,
  hasExistingSnapshotForBuild,
  defaultReviewer,
  defaultSnapshotLabel,
  submitting,
  errorMsg,
  onSubmit,
  onCancel,
}) => {
  const [category, setCategory] = useState<HighlightCategory>("concept");
  const [color, setColor] = useState<HighlightColor>("red");
  const [reviewer, setReviewer] = useState<string>(defaultReviewer || "Dospem 1");
  const [snapshotLabel, setSnapshotLabel] = useState<string>(defaultSnapshotLabel);
  const [comment, setComment] = useState<string>("");
  const commentRef = useRef<HTMLTextAreaElement | null>(null);

  useEffect(() => {
    commentRef.current?.focus();
  }, []);

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape") {
        e.stopPropagation();
        onCancel();
      }
    };
    window.addEventListener("keydown", onKey, true);
    return () => window.removeEventListener("keydown", onKey, true);
  }, [onCancel]);

  const handleSelectCategory = (nextCat: HighlightCategory) => {
    setCategory(nextCat);
    const meta = CATEGORY_OPTIONS.find((item) => item.value === nextCat);
    if (meta) {
      setColor(meta.defaultColor);
    }
  };

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!comment.trim() || submitting) return;
    onSubmit({
      category,
      color,
      reviewer: reviewer.trim(),
      snapshotLabel: snapshotLabel.trim(),
      comment: comment.trim(),
    });
  };

  return (
    <div
      className="revision-modal-backdrop"
      role="presentation"
      onClick={(e) => {
        if (e.target === e.currentTarget && !submitting) onCancel();
      }}
    >
      <div
        className="revision-modal"
        role="dialog"
        aria-modal="true"
        aria-labelledby="highlight-composer-title"
      >
        <div className="revision-modal-header">
          <div>
            <h2 id="highlight-composer-title" className="revision-modal-title">
              Catat Highlight &amp; Masukan Dospem
            </h2>
            <p className="revision-modal-loc">
              Halaman {draft.page} ({draft.mode === "text" ? "Seleksi Teks" : "Kotak Area"})
              {draft.sectionLabel ? ` | ${draft.sectionLabel}` : ""}
            </p>
          </div>
          <button
            type="button"
            className="toolbar-btn"
            onClick={onCancel}
            disabled={submitting}
            aria-label="Tutup form catatan revisi"
          >
            Tutup
          </button>
        </div>

        {draft.quotedText && (
          <div className="revision-quote-preview" aria-label="Cuplikan teks yang disorot">
            &ldquo;{draft.quotedText}&rdquo;
          </div>
        )}

        <form onSubmit={handleSubmit} className="revision-field">
          <div className="revision-field">
            <span className="revision-field-label">Kategori Masukan</span>
            <div className="revision-chip-row" role="group" aria-label="Pilih kategori masukan">
              {CATEGORY_OPTIONS.map((opt) => (
                <button
                  key={opt.value}
                  type="button"
                  className={`revision-chip-btn${category === opt.value ? " is-active" : ""}`}
                  aria-pressed={category === opt.value}
                  onClick={() => handleSelectCategory(opt.value)}
                >
                  {opt.label}
                </button>
              ))}
            </div>
          </div>

          <div className="revision-field">
            <span className="revision-field-label">Warna Highlight</span>
            <div className="revision-chip-row" role="group" aria-label="Pilih warna highlight">
              {COLOR_OPTIONS.map((opt) => (
                <button
                  key={opt.value}
                  type="button"
                  className={`revision-chip-btn${color === opt.value ? " is-active" : ""}`}
                  aria-pressed={color === opt.value}
                  onClick={() => setColor(opt.value)}
                >
                  {opt.label}
                </button>
              ))}
            </div>
          </div>

          <div className="revision-field">
            <label htmlFor="hl-reviewer" className="revision-field-label">
              Sumber Masukan
            </label>
            <div className="revision-chip-row">
              {REVIEWER_PRESETS.map((preset) => (
                <button
                  key={preset}
                  type="button"
                  className={`revision-chip-btn${reviewer === preset ? " is-active" : ""}`}
                  onClick={() => setReviewer(preset)}
                >
                  {preset}
                </button>
              ))}
            </div>
            <input
              id="hl-reviewer"
              type="text"
              className="revision-input"
              value={reviewer}
              onChange={(e) => setReviewer(e.target.value)}
              placeholder="Misal: Dospem 1 / Bu ..."
            />
          </div>

          {!hasExistingSnapshotForBuild && (
            <div className="revision-field">
              <label htmlFor="hl-snapshot-label" className="revision-field-label">
                Label Snapshot Build (dibekukan otomatis untuk build ini)
              </label>
              <input
                id="hl-snapshot-label"
                type="text"
                className="revision-input"
                value={snapshotLabel}
                onChange={(e) => setSnapshotLabel(e.target.value)}
                placeholder="Misal: Bimbingan 1 - Bab I-III"
              />
            </div>
          )}

          <div className="revision-field">
            <label htmlFor="hl-comment" className="revision-field-label">
              Catatan Kesalahan / Arahan Revisi
            </label>
            <textarea
              id="hl-comment"
              ref={commentRef}
              className="revision-textarea"
              value={comment}
              onChange={(e) => setComment(e.target.value)}
              placeholder="Tulis bagian yang salah atau arahan perbaikan dari dosen pembimbing..."
              required
            />
          </div>

          {errorMsg && (
            <div className="revision-error-inline" role="alert">
              {errorMsg}
            </div>
          )}

          <div className="revision-modal-actions">
            <button
              type="button"
              className="toolbar-btn"
              onClick={onCancel}
              disabled={submitting}
            >
              Batal
            </button>
            <button
              type="submit"
              className="revision-primary-btn"
              disabled={submitting || !comment.trim()}
            >
              {submitting ? "Menyimpan Snapshot..." : "Simpan Highlight"}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
};
