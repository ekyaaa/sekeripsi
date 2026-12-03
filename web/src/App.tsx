import React, { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { DocumentPaper } from "./components/DocumentPaper";
import { PdfEvidenceInspector } from "./components/PdfEvidenceInspector";
import { TocDrawer } from "./components/TocDrawer";
import type {
  ActiveCitationSelection,
  DocumentIndex,
  SyncedDocument,
} from "./types";

const generatedModules = import.meta.glob<{ default: unknown }>(
  "./generated/*.json",
  { eager: true }
);

function loadDocumentIndex(): DocumentIndex {
  const mod = generatedModules["./generated/index.json"];
  if (mod && typeof mod.default === "object" && mod.default !== null) {
    return mod.default as DocumentIndex;
  }
  return { documents: [] };
}

function loadSyncedDocument(slug: string): SyncedDocument | null {
  const mod = generatedModules[`./generated/${slug}.json`];
  if (mod && typeof mod.default === "object" && mod.default !== null) {
    return mod.default as SyncedDocument;
  }
  return null;
}

export const App: React.FC = () => {
  const docIndex = useMemo(() => loadDocumentIndex(), []);
  const [activeSlug, setActiveSlug] = useState<string>(() => {
    const params = new URLSearchParams(window.location.search);
    const requested = params.get("doc");
    if (requested && docIndex.documents.some((d) => d.slug === requested)) {
      return requested;
    }
    return docIndex.documents[0]?.slug ?? "";
  });

  const [theme, setTheme] = useState<"light" | "dark">(() => {
    const saved = window.localStorage.getItem("sekeripsi-theme");
    return saved === "dark" ? "dark" : "light";
  });

  const [tocOpen, setTocOpen] = useState<boolean>(false);
  const [activeSelection, setActiveSelection] =
    useState<ActiveCitationSelection | null>(null);
  const lastTriggerRef = useRef<HTMLElement | null>(null);
  const tocBtnRef = useRef<HTMLButtonElement | null>(null);

  const activeDoc = useMemo(
    () => (activeSlug ? loadSyncedDocument(activeSlug) : null),
    [activeSlug]
  );

  useEffect(() => {
    document.documentElement.setAttribute("data-theme", theme);
    window.localStorage.setItem("sekeripsi-theme", theme);
  }, [theme]);

  useEffect(() => {
    if (activeDoc) {
      document.title = `${activeDoc.meta.shortTitle} | Pratinjau Skripsi & Bukti Sitasi`;
    } else {
      document.title = "Pratinjau Dokumen Skripsi & Bukti Sitasi PDF";
    }
  }, [activeDoc]);

  const handleSelectDoc = useCallback((slug: string) => {
    setActiveSlug(slug);
    setActiveSelection(null);
    setTocOpen(false);
    const url = new URL(window.location.href);
    url.searchParams.set("doc", slug);
    window.history.replaceState({}, "", url.toString());
    window.scrollTo({ top: 0 });
  }, []);

  const handleCloseEvidence = useCallback(() => {
    setActiveSelection(null);
    requestAnimationFrame(() => {
      lastTriggerRef.current?.focus();
    });
  }, []);

  const handleCloseToc = useCallback(() => {
    setTocOpen(false);
    requestAnimationFrame(() => {
      tocBtnRef.current?.focus();
    });
  }, []);

  const handleSelectCitation = useCallback(
    (instanceId: string, evidenceIds: string[]) => {
      if (evidenceIds.length === 0) return;
      if (document.activeElement instanceof HTMLElement) {
        lastTriggerRef.current = document.activeElement;
      }
      setActiveSelection((prev) => {
        if (prev && prev.instanceId === instanceId) {
          return null;
        }
        return {
          instanceId,
          evidenceIds,
          activeIndex: 0,
        };
      });
    },
    []
  );

  useEffect(() => {
    const onKeyDown = (e: KeyboardEvent) => {
      if (e.key === "Escape") {
        if (tocOpen) {
          handleCloseToc();
        } else if (activeSelection) {
          handleCloseEvidence();
        }
      }
    };
    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, [tocOpen, activeSelection, handleCloseToc, handleCloseEvidence]);

  const isSplit = Boolean(activeSelection && activeDoc);

  return (
    <>
      <a href="#main-content" className="skip-link">
        Lewati ke isi naskah
      </a>

      <header className="top-bar">
        <div className="top-bar-left">
          <span className="brand-mark">Arsip Skripsi</span>
          {docIndex.documents.length > 0 && (
            <nav className="doc-switcher" aria-label="Pilih dokumen LaTeX">
              {docIndex.documents.map((item) => {
                const isCurrent = item.slug === activeSlug;
                return (
                  <button
                    key={item.slug}
                    type="button"
                    className={`doc-tab${isCurrent ? " is-active" : ""}`}
                    aria-current={isCurrent ? "page" : undefined}
                    onClick={() => handleSelectDoc(item.slug)}
                  >
                    <span>{item.shortTitle}</span>
                    <span className="doc-tab-count" title="Jumlah referensi PDF terverifikasi">
                      {item.citationCount} PDF
                    </span>
                  </button>
                );
              })}
            </nav>
          )}
        </div>

        <div className="top-bar-right">
          {activeDoc && (
            <button
              ref={tocBtnRef}
              type="button"
              className={`toolbar-btn${tocOpen ? " is-active" : ""}`}
              aria-expanded={tocOpen}
              onClick={() => setTocOpen((v) => !v)}
            >
              <span>Daftar Isi</span>
            </button>
          )}

          {activeDoc?.meta.compiledPdfUrl && (
            <a
              href={activeDoc.meta.compiledPdfUrl}
              target="_blank"
              rel="noreferrer"
              className="toolbar-btn"
              title="Buka PDF hasil kompilasi LaTeX sebagai acuan cetak"
            >
              <span>PDF LaTeX</span>
            </a>
          )}

          <button
            type="button"
            className="toolbar-btn"
            aria-pressed={theme === "dark"}
            onClick={() => setTheme((t) => (t === "light" ? "dark" : "light"))}
          >
            <span>{theme === "light" ? "Mode Gelap" : "Mode Terang"}</span>
          </button>
        </div>
      </header>

      <TocDrawer
        open={tocOpen}
        entries={activeDoc?.toc ?? []}
        frontmatter={activeDoc?.frontmatter}
        onClose={handleCloseToc}
      />

      <main
        id="main-content"
        className={`workspace-shell${isSplit ? " is-split" : ""}`}
      >
        <div className="manuscript-pane">
          {!activeDoc ? (
            <div className="state-card" role="status">
              <h1 className="state-title">Naskah belum tersedia</h1>
              <p className="state-desc">
                Belum ada dokumen LaTeX aktif yang disinkronkan. Aktifkan manifest document.json pada folder di dalam latex/ (&quot;active&quot;: true) lalu jalankan npm run sync untuk menghasilkan pratinjau dokumen otomatis.
              </p>
            </div>
          ) : (
            <DocumentPaper
              doc={activeDoc}
              activeSelection={activeSelection}
              onSelectCitation={handleSelectCitation}
            />
          )}
        </div>

        {isSplit && activeSelection && activeDoc && (
          <PdfEvidenceInspector
            selection={activeSelection}
            evidences={activeDoc.evidences}
            bibliography={activeDoc.bibliography}
            onSwitchSource={(idx) =>
              setActiveSelection((prev) =>
                prev ? { ...prev, activeIndex: idx } : null
              )
            }
            onClose={handleCloseEvidence}
          />
        )}
      </main>
    </>
  );
};
