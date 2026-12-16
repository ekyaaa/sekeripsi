import React, { useCallback, useEffect, useMemo, useRef, useState } from "react";
import {
  AuthRequiredError,
  addHighlightComment,
  createHighlight,
  createPinnedSnapshot,
  deleteHighlight,
  detectRevisionSession,
  exportRevisionsMarkdown,
  fetchHighlights,
  fetchSnapshotDocument,
  fetchSnapshots,
  fetchTimeline,
  loginWithMagicToken,
  loginWithPassword,
  logoutSession,
  restoreHighlight,
  updateHighlight,
} from "./api/revisionApi";
import { AccessManagerModal } from "./components/AccessManagerModal";
import { AuthModal } from "./components/AuthModal";
import { CompiledPdfViewer, type PdfJumpRequest } from "./components/CompiledPdfViewer";
import { DocumentPaper } from "./components/DocumentPaper";
import { HighlightComposer } from "./components/HighlightComposer";
import { PdfEvidenceInspector } from "./components/PdfEvidenceInspector";
import { RevisionPanel } from "./components/RevisionPanel";
import { SnapshotComparePane } from "./components/SnapshotComparePane";
import { TocDrawer } from "./components/TocDrawer";
import type {
  ActiveCitationSelection,
  AuthUser,
  DocumentIndex,
  HighlightCategory,
  HighlightColor,
  PendingHighlightDraft,
  RevisionBackendMode,
  RevisionHighlightRecord,
  RevisionStatus,
  SnapshotRecord,
  SyncedDocument,
  TimelineEntry,
} from "./types";
import { withBaseUrl } from "./utils/assetUrl";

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

  const [viewMode, setViewMode] = useState<"pdf" | "html">(() => {
    const params = new URLSearchParams(window.location.search);
    const requested = params.get("view");
    if (requested === "html" || requested === "pdf") {
      return requested;
    }
    return "pdf";
  });

  const [theme, setTheme] = useState<"light" | "dark">(() => {
    const saved = window.localStorage.getItem("sekeripsi-theme");
    return saved === "dark" ? "dark" : "light";
  });

  const [tocOpen, setTocOpen] = useState<boolean>(false);
  const [pdfJump, setPdfJump] = useState<PdfJumpRequest | null>(null);
  const [activeSelection, setActiveSelection] =
    useState<ActiveCitationSelection | null>(null);

  const [revisionMode, setRevisionMode] = useState<RevisionBackendMode>("offline");
  const [authRequired, setAuthRequired] = useState<boolean>(false);
  const [authUser, setAuthUser] = useState<AuthUser | null>(null);
  const [authModalOpen, setAuthModalOpen] = useState<boolean>(false);
  const [authSubmitting, setAuthSubmitting] = useState<boolean>(false);
  const [authModalError, setAuthModalError] = useState<string | null>(null);
  const [accessManagerOpen, setAccessManagerOpen] = useState<boolean>(false);
  const [authToast, setAuthToast] = useState<string | null>(null);

  const [snapshots, setSnapshots] = useState<SnapshotRecord[]>([]);
  const [highlights, setHighlights] = useState<RevisionHighlightRecord[]>([]);
  const [timelineEntries, setTimelineEntries] = useState<TimelineEntry[]>([]);
  const [includeDeletedRevisions, setIncludeDeletedRevisions] = useState<boolean>(false);
  const [revisionsLoading, setRevisionsLoading] = useState<boolean>(false);
  const [activeSnapshotId, setActiveSnapshotId] = useState<string | null>(null);
  const [snapshotDoc, setSnapshotDoc] = useState<SyncedDocument | null>(null);
  const [revisionPanelOpen, setRevisionPanelOpen] = useState<boolean>(false);
  const [compareLiveOpen, setCompareLiveOpen] = useState<boolean>(false);
  const [activeHighlightId, setActiveHighlightId] = useState<string | null>(null);
  const [composerDraft, setComposerDraft] = useState<PendingHighlightDraft | null>(null);
  const [composerSubmitting, setComposerSubmitting] = useState<boolean>(false);
  const [composerError, setComposerError] = useState<string | null>(null);

  const lastTriggerRef = useRef<HTMLElement | null>(null);
  const tocBtnRef = useRef<HTMLButtonElement | null>(null);
  const magicPromiseRef = useRef<Promise<void> | null>(null);
  const magicHandledRef = useRef<boolean>(false);

  const clearPrivateRevisionState = useCallback(() => {
    setSnapshots([]);
    setHighlights([]);
    setTimelineEntries([]);
    setActiveSnapshotId(null);
    setSnapshotDoc(null);
    setRevisionPanelOpen(false);
    setCompareLiveOpen(false);
    setActiveHighlightId(null);
    setComposerDraft(null);
  }, []);

  const liveDoc = useMemo(
    () => (activeSlug ? loadSyncedDocument(activeSlug) : null),
    [activeSlug]
  );

  const activeSnapshot = useMemo(
    () => snapshots.find((s) => s.id === activeSnapshotId) ?? null,
    [snapshots, activeSnapshotId]
  );

  const activeDoc = activeSnapshotId && snapshotDoc ? snapshotDoc : liveDoc;
  const hasCompiledPdf = Boolean(activeDoc?.meta.compiledPdfUrl || activeSnapshot?.pdfUrl);
  const effectiveViewMode: "pdf" | "html" = hasCompiledPdf ? viewMode : "html";

  useEffect(() => {
    if (magicHandledRef.current) return;
    magicHandledRef.current = true;
    const match = window.location.hash.match(/^#login_token=([^&]+)$/);
    if (!match) return;
    const rawToken = decodeURIComponent(match[1]);
    window.history.replaceState(null, "", `${window.location.pathname}${window.location.search}`);
    const task = (async () => {
      try {
        const user = await loginWithMagicToken(rawToken);
        setAuthUser(user);
        setAuthModalError(null);
        setAuthModalOpen(false);
        setAuthToast(`Berhasil masuk sebagai ${user.displayName}.`);
      } catch (err) {
        setAuthModalError(
          err instanceof Error ? err.message : "Tautan login cepat tidak valid atau sudah kedaluwarsa."
        );
        setAuthModalOpen(true);
      } finally {
        magicPromiseRef.current = null;
      }
    })();
    magicPromiseRef.current = task;
  }, []);

  useEffect(() => {
    if (!authToast) return;
    const timer = window.setTimeout(() => setAuthToast(null), 4500);
    return () => window.clearTimeout(timer);
  }, [authToast]);

  const reloadRevisions = useCallback(
    async (slug: string) => {
      if (magicPromiseRef.current) {
        await magicPromiseRef.current;
      }
      if (!slug) {
        clearPrivateRevisionState();
        return;
      }
      setRevisionsLoading(true);
      try {
        const session = await detectRevisionSession();
        setRevisionMode(session.mode);
        setAuthRequired(session.authRequired);
        setAuthUser(session.user);
        if (session.mode === "offline" || session.mode === "auth_required") {
          clearPrivateRevisionState();
          return;
        }
        const [snaps, hls, tl] = await Promise.all([
          fetchSnapshots(slug, session.mode),
          fetchHighlights({
            docSlug: slug,
            mode: session.mode,
            includeDeleted: includeDeletedRevisions,
          }),
          fetchTimeline({ docSlug: slug, mode: session.mode }),
        ]);
        setSnapshots(snaps);
        setHighlights(hls);
        setTimelineEntries(tl);
      } catch (err) {
        if (err instanceof AuthRequiredError) {
          clearPrivateRevisionState();
          setAuthRequired(true);
          setAuthUser(null);
          setRevisionMode("auth_required");
        }
      } finally {
        setRevisionsLoading(false);
      }
    },
    [clearPrivateRevisionState, includeDeletedRevisions]
  );

  useEffect(() => {
    void reloadRevisions(activeSlug);
  }, [activeSlug, reloadRevisions]);

  useEffect(() => {
    if (!activeSnapshot) {
      setSnapshotDoc(null);
      setCompareLiveOpen(false);
      return;
    }
    let cancelled = false;
    fetchSnapshotDocument(activeSnapshot, revisionMode)
      .then((loaded) => {
        if (!cancelled) setSnapshotDoc(loaded);
      })
      .catch(() => {
        if (!cancelled) setSnapshotDoc(null);
      });
    return () => {
      cancelled = true;
    };
  }, [activeSnapshot, revisionMode]);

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

  const matchingLiveSnapshot = useMemo(() => {
    if (!liveDoc) return null;
    return snapshots.find((s) => s.sourceHash === liveDoc.sourceHash) ?? null;
  }, [liveDoc, snapshots]);

  const displayedSnapshotId = activeSnapshotId ?? matchingLiveSnapshot?.id ?? null;

  const visiblePageHighlights = useMemo(() => {
    if (!displayedSnapshotId) return [];
    return highlights.filter((h) => !h.deletedAt && h.snapshotId === displayedSnapshotId);
  }, [highlights, displayedSnapshotId]);

  const openRevisionCount = useMemo(
    () =>
      highlights.filter(
        (h) => !h.deletedAt && (h.status === "open" || h.status === "in_progress")
      ).length,
    [highlights]
  );

  const handleSelectDoc = useCallback((slug: string) => {
    setActiveSlug(slug);
    setActiveSelection(null);
    setTocOpen(false);
    setPdfJump(null);
    setActiveSnapshotId(null);
    setActiveHighlightId(null);
    setCompareLiveOpen(false);
    const url = new URL(window.location.href);
    url.searchParams.set("doc", slug);
    window.history.replaceState({}, "", url.toString());
    window.scrollTo({ top: 0 });
  }, []);

  const handleSwitchViewMode = useCallback((nextMode: "pdf" | "html") => {
    setViewMode(nextMode);
    setActiveSelection(null);
    const url = new URL(window.location.href);
    url.searchParams.set("view", nextMode);
    window.history.replaceState({}, "", url.toString());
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

  const handleTocNavigate = useCallback(
    (targetId: string) => {
      setTocOpen(false);
      if (effectiveViewMode === "pdf") {
        const physicalPage = activeDoc?.pdfOverlay?.idToPhysicalPage?.[targetId];
        if (physicalPage) {
          setPdfJump({ page: physicalPage, seq: Date.now() });
        }
        return;
      }
      requestAnimationFrame(() => {
        const el = document.getElementById(targetId);
        if (el) {
          const prefersReduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
          el.scrollIntoView({ behavior: prefersReduced ? "auto" : "smooth", block: "start" });
        }
      });
    },
    [effectiveViewMode, activeDoc]
  );

  const handleSelectCitation = useCallback(
    (instanceId: string, evidenceIds: string[]) => {
      if (evidenceIds.length === 0) return;
      if (document.activeElement instanceof HTMLElement) {
        lastTriggerRef.current = document.activeElement;
      }
      setRevisionPanelOpen(false);
      setCompareLiveOpen(false);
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

  const handleToggleRevisionPanel = useCallback(() => {
    setRevisionPanelOpen((prev) => {
      const next = !prev;
      if (next) {
        setActiveSelection(null);
        setCompareLiveOpen(false);
      }
      return next;
    });
  }, []);

  const handleSwitchSnapshot = useCallback((snapshotId: string | null) => {
    setActiveSnapshotId(snapshotId);
    setActiveHighlightId(null);
    setActiveSelection(null);
    if (!snapshotId) {
      setCompareLiveOpen(false);
    }
  }, []);

  const handleAuthExpired = useCallback(
    (message?: string) => {
      clearPrivateRevisionState();
      setAuthRequired(true);
      setAuthUser(null);
      setRevisionMode("auth_required");
      setAccessManagerOpen(false);
      setAuthModalError(message || "Sesi berakhir. Silakan masuk kembali.");
      setAuthModalOpen(true);
    },
    [clearPrivateRevisionState]
  );

  const handleLoginSubmit = useCallback(
    async (username: string, password: string) => {
      setAuthSubmitting(true);
      try {
        const user = await loginWithPassword(username, password);
        setAuthUser(user);
        setAuthModalOpen(false);
        setAuthModalError(null);
        setAuthToast(`Berhasil masuk sebagai ${user.displayName}.`);
        await reloadRevisions(activeSlug);
      } finally {
        setAuthSubmitting(false);
      }
    },
    [activeSlug, reloadRevisions]
  );

  const handleLogout = useCallback(async () => {
    try {
      await logoutSession();
    } catch {
      // Ignore network errors when clearing local session state
    }
    clearPrivateRevisionState();
    setAuthUser(null);
    setAccessManagerOpen(false);
    setRevisionMode("auth_required");
    setAuthToast("Anda telah keluar dari sesi revisi.");
  }, [clearPrivateRevisionState]);

  const handlePinSnapshot = useCallback(async () => {
    if (!liveDoc) return;
    try {
      const snap = await createPinnedSnapshot({
        docSlug: liveDoc.meta.slug,
        sourceHash: liveDoc.sourceHash,
      });
      await reloadRevisions(liveDoc.meta.slug);
      setActiveSnapshotId(snap.id);
    } catch (err) {
      if (err instanceof AuthRequiredError) {
        handleAuthExpired(err.message);
      }
    }
  }, [liveDoc, reloadRevisions, handleAuthExpired]);

  const handleSubmitHighlight = useCallback(
    async (values: {
      category: HighlightCategory;
      color: HighlightColor;
      reviewer: string;
      snapshotLabel: string;
      comment: string;
    }) => {
      if (!composerDraft || !activeDoc) return;
      setComposerSubmitting(true);
      setComposerError(null);
      try {
        const created = await createHighlight({
          docSlug: activeDoc.meta.slug,
          sourceHash: activeDoc.sourceHash,
          snapshotId: activeSnapshotId,
          snapshotLabel: values.snapshotLabel,
          page: composerDraft.page,
          mode: composerDraft.mode,
          rects: composerDraft.rects,
          quotedText: composerDraft.quotedText,
          sectionId: composerDraft.sectionId,
          sectionLabel: composerDraft.sectionLabel,
          color: values.color,
          category: values.category,
          reviewer: values.reviewer,
          comment: values.comment,
        });
        await reloadRevisions(activeDoc.meta.slug);
        setComposerDraft(null);
        setActiveHighlightId(created.id);
        setActiveSelection(null);
        setCompareLiveOpen(false);
        setRevisionPanelOpen(true);
      } catch (err) {
        if (err instanceof AuthRequiredError) {
          handleAuthExpired(err.message);
          return;
        }
        setComposerError(err instanceof Error ? err.message : "Gagal menyimpan highlight.");
      } finally {
        setComposerSubmitting(false);
      }
    },
    [composerDraft, activeDoc, activeSnapshotId, reloadRevisions, handleAuthExpired]
  );

  const handleJumpToHighlight = useCallback(
    (item: RevisionHighlightRecord) => {
      setViewMode("pdf");
      setActiveHighlightId(item.id);
      if (item.snapshotId && item.snapshotId !== activeSnapshotId) {
        setActiveSnapshotId(item.snapshotId);
      }
      setPdfJump({
        page: item.page,
        topRatio: item.rects[0]?.top ?? 0,
        seq: Date.now(),
      });
    },
    [activeSnapshotId]
  );

  const handleSelectHighlightOnPdf = useCallback((highlightId: string) => {
    setActiveHighlightId(highlightId);
    setActiveSelection(null);
    setCompareLiveOpen(false);
    setRevisionPanelOpen(true);
  }, []);

  const handleUpdateHighlight = useCallback(
    async (
      id: string,
      payload: { status?: RevisionStatus; resolutionNote?: string; comment?: string }
    ) => {
      if (!activeSlug) return;
      try {
        await updateHighlight(id, {
          ...payload,
          activeSourceHash: liveDoc?.sourceHash,
        });
        await reloadRevisions(activeSlug);
      } catch (err) {
        if (err instanceof AuthRequiredError) {
          handleAuthExpired(err.message);
          return;
        }
        throw err;
      }
    },
    [activeSlug, liveDoc?.sourceHash, reloadRevisions, handleAuthExpired]
  );

  const handleDeleteHighlight = useCallback(
    async (id: string) => {
      if (!activeSlug) return;
      try {
        const res = await deleteHighlight(id);
        if (activeHighlightId === id && !includeDeletedRevisions) {
          setActiveHighlightId(null);
        }
        if (res.prunedSnapshot && activeSnapshotId) {
          const stillExists = snapshots.some(
            (s) => s.id === activeSnapshotId && highlights.some((h) => h.id !== id && h.snapshotId === s.id)
          );
          if (!stillExists) {
            setActiveSnapshotId(null);
          }
        }
        await reloadRevisions(activeSlug);
      } catch (err) {
        if (err instanceof AuthRequiredError) {
          handleAuthExpired(err.message);
          return;
        }
        throw err;
      }
    },
    [
      activeSlug,
      activeHighlightId,
      activeSnapshotId,
      includeDeletedRevisions,
      snapshots,
      highlights,
      reloadRevisions,
      handleAuthExpired,
    ]
  );

  const handleAddHighlightComment = useCallback(
    async (highlightId: string, note: string) => {
      if (!activeSlug) return;
      try {
        await addHighlightComment(highlightId, note, liveDoc?.sourceHash);
        await reloadRevisions(activeSlug);
      } catch (err) {
        if (err instanceof AuthRequiredError) {
          handleAuthExpired(err.message);
          return;
        }
        throw err;
      }
    },
    [activeSlug, liveDoc?.sourceHash, reloadRevisions, handleAuthExpired]
  );

  const handleRestoreHighlight = useCallback(
    async (highlightId: string) => {
      if (!activeSlug) return;
      try {
        await restoreHighlight(highlightId);
        await reloadRevisions(activeSlug);
      } catch (err) {
        if (err instanceof AuthRequiredError) {
          handleAuthExpired(err.message);
          return;
        }
        throw err;
      }
    },
    [activeSlug, reloadRevisions, handleAuthExpired]
  );

  const handleExportMarkdown = useCallback(async () => {
    if (!activeSlug) return;
    try {
      const md = await exportRevisionsMarkdown(activeSlug, revisionMode);
      if (navigator.clipboard?.writeText) {
        await navigator.clipboard.writeText(md).catch(() => {});
      }
      const blob = new Blob([md], { type: "text/markdown;charset=utf-8" });
      const url = URL.createObjectURL(blob);
      const link = document.createElement("a");
      link.href = url;
      link.download = `revisi-${activeSlug}.md`;
      document.body.appendChild(link);
      link.click();
      link.remove();
      URL.revokeObjectURL(url);
    } catch (err) {
      if (err instanceof AuthRequiredError) {
        handleAuthExpired(err.message);
        return;
      }
      throw err;
    }
  }, [activeSlug, revisionMode, handleAuthExpired]);

  useEffect(() => {
    const onKeyDown = (e: KeyboardEvent) => {
      if (e.key === "Escape") {
        if (composerDraft || authModalOpen || accessManagerOpen) {
          return;
        }
        if (tocOpen) {
          handleCloseToc();
        } else if (activeSelection) {
          handleCloseEvidence();
        } else if (compareLiveOpen) {
          setCompareLiveOpen(false);
        } else if (revisionPanelOpen) {
          setRevisionPanelOpen(false);
        }
      }
    };
    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, [
    composerDraft,
    authModalOpen,
    accessManagerOpen,
    tocOpen,
    activeSelection,
    compareLiveOpen,
    revisionPanelOpen,
    handleCloseToc,
    handleCloseEvidence,
  ]);

  const isEvidenceSplit = Boolean(activeSelection && activeDoc);
  const isCompareSplit = Boolean(compareLiveOpen && activeSnapshot && liveDoc);
  const isRevisionSplit = Boolean(revisionPanelOpen && activeDoc);
  const isSplit = isEvidenceSplit || isCompareSplit || isRevisionSplit;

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
          {activeDoc && hasCompiledPdf && (
            <div className="view-mode-switch" role="group" aria-label="Mode tampilan naskah">
              <button
                type="button"
                className={`view-mode-btn${effectiveViewMode === "pdf" ? " is-active" : ""}`}
                aria-pressed={effectiveViewMode === "pdf"}
                onClick={() => handleSwitchViewMode("pdf")}
              >
                PDF Asli
              </button>
              <button
                type="button"
                className={`view-mode-btn${effectiveViewMode === "html" ? " is-active" : ""}`}
                aria-pressed={effectiveViewMode === "html"}
                onClick={() => handleSwitchViewMode("html")}
              >
                Teks HTML
              </button>
            </div>
          )}

          {activeDoc && (
            revisionMode === "auth_required" ? (
              <button
                type="button"
                className="toolbar-btn"
                onClick={() => {
                  setAuthModalError(null);
                  setAuthModalOpen(true);
                }}
              >
                <span>Masuk Revisi</span>
              </button>
            ) : (
              <button
                type="button"
                className={`toolbar-btn${revisionPanelOpen ? " is-active" : ""}`}
                aria-expanded={revisionPanelOpen}
                onClick={handleToggleRevisionPanel}
              >
                <span>Revisi</span>
                {openRevisionCount > 0 && (
                  <span className="top-bar-count-badge" aria-label={`${openRevisionCount} revisi belum selesai`}>
                    {openRevisionCount}
                  </span>
                )}
              </button>
            )
          )}

          {authRequired && authUser && (
            <button
              type="button"
              className="toolbar-btn auth-account-btn"
              onClick={() => setAccessManagerOpen(true)}
              title="Kelola akun, password, dan tautan akses dosen"
            >
              <span>{authUser.displayName}</span>
            </button>
          )}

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

          {(activeSnapshot?.pdfUrl || activeDoc?.meta.compiledPdfUrl) && (
            <a
              href={
                activeSnapshot
                  ? withBaseUrl(activeSnapshot.pdfUrl)
                  : withBaseUrl(
                      `${activeDoc?.meta.compiledPdfUrl}?v=${encodeURIComponent(
                        `${activeDoc?.sourceHash ?? ""}-${activeDoc?.pdfOverlay?.totalPages ?? 0}`
                      )}`
                    )
              }
              target="_blank"
              rel="noreferrer"
              className="toolbar-btn"
              title="Buka atau unduh berkas PDF hasil kompilasi XeLaTeX di tab baru"
            >
              <span>Buka PDF</span>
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
        onNavigate={handleTocNavigate}
        onClose={handleCloseToc}
      />

      <main
        id="main-content"
        className={`workspace-shell${isSplit ? " is-split" : ""}${effectiveViewMode === "pdf" && activeDoc ? " is-pdf-mode" : ""}`}
      >
        <div
          className={`manuscript-pane${effectiveViewMode === "pdf" && activeDoc ? " is-pdf-mode" : ""}`}
        >
          {!activeDoc ? (
            <div className="state-card" role="status">
              <h1 className="state-title">Naskah belum tersedia</h1>
              <p className="state-desc">
                Belum ada dokumen LaTeX aktif yang disinkronkan. Aktifkan manifest document.json pada folder di dalam latex/ (&quot;active&quot;: true) lalu jalankan npm run sync untuk menghasilkan pratinjau dokumen otomatis.
              </p>
            </div>
          ) : effectiveViewMode === "pdf" ? (
            <CompiledPdfViewer
              doc={activeDoc}
              activeSnapshot={activeSnapshot}
              snapshots={snapshots}
              revisionHighlights={visiblePageHighlights}
              activeHighlightId={activeHighlightId}
              revisionMode={revisionMode}
              compareLiveOpen={compareLiveOpen}
              activeSelection={activeSelection}
              jumpRequest={pdfJump}
              onSelectCitation={handleSelectCitation}
              onFallbackHtml={() => handleSwitchViewMode("html")}
              onSwitchSnapshot={handleSwitchSnapshot}
              onPinSnapshot={handlePinSnapshot}
              onToggleCompareLive={() => {
                setCompareLiveOpen((v) => !v);
                setRevisionPanelOpen(false);
                setActiveSelection(null);
              }}
              onOpenComposer={(draft) => {
                setComposerError(null);
                setComposerDraft(draft);
              }}
              onSelectHighlight={handleSelectHighlightOnPdf}
            />
          ) : (
            <DocumentPaper
              doc={activeDoc}
              activeSelection={activeSelection}
              onSelectCitation={handleSelectCitation}
            />
          )}
        </div>

        {isEvidenceSplit && activeSelection && activeDoc && (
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

        {isCompareSplit && liveDoc && (
          <SnapshotComparePane
            liveDoc={liveDoc}
            initialPage={pdfJump?.page ?? 1}
            onClose={() => setCompareLiveOpen(false)}
          />
        )}

        {isRevisionSplit && (
          <RevisionPanel
            highlights={highlights}
            snapshots={snapshots}
            timelineEntries={timelineEntries}
            activeHighlightId={activeHighlightId}
            revisionMode={revisionMode}
            loading={revisionsLoading}
            includeDeleted={includeDeletedRevisions}
            onToggleIncludeDeleted={setIncludeDeletedRevisions}
            onJumpToHighlight={handleJumpToHighlight}
            onSwitchSnapshot={(sid) => {
              if (sid) setViewMode("pdf");
              handleSwitchSnapshot(sid);
            }}
            onUpdateHighlight={handleUpdateHighlight}
            onAddComment={handleAddHighlightComment}
            onDeleteHighlight={handleDeleteHighlight}
            onRestoreHighlight={handleRestoreHighlight}
            onExportMarkdown={handleExportMarkdown}
            onRequestLogin={() => {
              setRevisionPanelOpen(false);
              setAuthModalError(null);
              setAuthModalOpen(true);
            }}
            onClose={() => setRevisionPanelOpen(false)}
          />
        )}
      </main>

      {authToast && (
        <div className="auth-toast" role="status" aria-live="polite">
          <span>{authToast}</span>
          <button
            type="button"
            className="pdf-ctrl-btn"
            onClick={() => setAuthToast(null)}
            aria-label="Tutup notifikasi"
          >
            Tutup
          </button>
        </div>
      )}

      {composerDraft && activeDoc && (
        <HighlightComposer
          draft={composerDraft}
          hasExistingSnapshotForBuild={Boolean(displayedSnapshotId)}
          defaultReviewer={authUser?.displayName || highlights[0]?.reviewer || "Dospem 1"}
          defaultSnapshotLabel={`Bimbingan ${snapshots.length + 1}`}
          submitting={composerSubmitting}
          errorMsg={composerError}
          onSubmit={handleSubmitHighlight}
          onCancel={() => setComposerDraft(null)}
        />
      )}

      <AuthModal
        open={authModalOpen}
        initialError={authModalError}
        submitting={authSubmitting}
        onSubmit={handleLoginSubmit}
        onClose={() => {
          setAuthModalOpen(false);
          setAuthModalError(null);
        }}
      />

      {authUser && (
        <AccessManagerModal
          open={accessManagerOpen}
          user={authUser}
          onLogout={handleLogout}
          onAuthExpired={handleAuthExpired}
          onClose={() => setAccessManagerOpen(false)}
        />
      )}
    </>
  );
};
