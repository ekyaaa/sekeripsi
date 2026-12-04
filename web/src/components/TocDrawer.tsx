import React, { useEffect, useRef } from "react";
import type { DocumentFrontmatter, TocEntry } from "../types";

interface TocDrawerProps {
  open: boolean;
  entries: TocEntry[];
  frontmatter?: DocumentFrontmatter;
  onNavigate: (targetId: string) => void;
  onClose: () => void;
}

export const TocDrawer: React.FC<TocDrawerProps> = ({
  open,
  entries,
  frontmatter,
  onNavigate,
  onClose,
}) => {
  const closeRef = useRef<HTMLButtonElement | null>(null);

  useEffect(() => {
    if (open) {
      closeRef.current?.focus();
    }
  }, [open]);

  if (!open) return null;

  const handleClick = (e: React.MouseEvent<HTMLAnchorElement>, id: string) => {
    e.preventDefault();
    onNavigate(id);
  };

  return (
    <>
      <div className="toc-backdrop" onClick={onClose} aria-hidden="true" />
      <nav
        className="toc-drawer"
        role="dialog"
        aria-modal="true"
        aria-label="Daftar Isi Dokumen"
      >
        <div className="toc-header">
          <h2 className="toc-title">Daftar Isi</h2>
          <button
            ref={closeRef}
            type="button"
            className="toolbar-btn"
            onClick={onClose}
            aria-label="Tutup Daftar Isi"
          >
            Tutup
          </button>
        </div>
        <ul className="toc-list">
          {frontmatter?.hasApprovalPage && (
            <li>
              <a
                href="#halaman-pengesahan"
                className="toc-link level-1"
                onClick={(e) => handleClick(e, "halaman-pengesahan")}
              >
                <span>HALAMAN PENGESAHAN</span>
              </a>
            </li>
          )}
          {frontmatter?.hasTocPage && (
            <li>
              <a
                href="#daftar-isi"
                className="toc-link level-1"
                onClick={(e) => handleClick(e, "daftar-isi")}
              >
                <span>DAFTAR ISI</span>
              </a>
            </li>
          )}
          {frontmatter?.hasListOfFiguresPage && (
            <li>
              <a
                href="#daftar-gambar"
                className="toc-link level-1"
                onClick={(e) => handleClick(e, "daftar-gambar")}
              >
                <span>DAFTAR GAMBAR</span>
              </a>
            </li>
          )}
          {frontmatter?.hasListOfTablesPage && (
            <li>
              <a
                href="#daftar-tabel"
                className="toc-link level-1"
                onClick={(e) => handleClick(e, "daftar-tabel")}
              >
                <span>DAFTAR TABEL</span>
              </a>
            </li>
          )}
          {entries.map((entry) => (
            <li key={entry.id}>
              <a
                href={`#${entry.id}`}
                className={`toc-link level-${entry.level}`}
                onClick={(e) => handleClick(e, entry.id)}
              >
                {entry.number && <span className="heading-num">{entry.number}</span>}
                <span>{entry.title}</span>
              </a>
            </li>
          ))}
          <li>
            <a
              href="#daftar-pustaka-heading"
              className="toc-link level-1"
              onClick={(e) => handleClick(e, "daftar-pustaka-heading")}
            >
              <span>DAFTAR PUSTAKA</span>
            </a>
          </li>
        </ul>
      </nav>
    </>
  );
};
