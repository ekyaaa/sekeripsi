import * as pdfjsLib from "pdfjs-dist";
import React, { useCallback, useEffect, useRef, useState } from "react";
import type { ActiveCitationSelection, BibEntry, EvidenceRecord } from "../types";
import { withBaseUrl } from "../utils/assetUrl";

const pdfWorkerUrl = new URL(
  "pdfjs-dist/build/pdf.worker.min.mjs",
  import.meta.url
);
pdfWorkerUrl.searchParams.set("mime", "js");
pdfjsLib.GlobalWorkerOptions.workerSrc = pdfWorkerUrl.toString();

interface PdfEvidenceInspectorProps {
  selection: ActiveCitationSelection;
  evidences: Record<string, EvidenceRecord>;
  bibliography: BibEntry[];
  onSwitchSource: (index: number) => void;
  onClose: () => void;
}

interface TextItemLike {
  str: string;
  transform: number[];
  width: number;
  height: number;
}

function toCompactAlnum(text: string): string {
  return text
    .normalize("NFKC")
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, "");
}

type HighlightStatus = "matching" | "matched" | "failed";

interface PdfPageSheetProps {
  pdfDoc: pdfjsLib.PDFDocumentProxy;
  pageNumber: number;
  isTargetPage: boolean;
  quoteToMatch: string | null;
  targetWidthPx: number;
  viewportEl: HTMLDivElement | null;
  onHighlightStatus: (status: HighlightStatus) => void;
  registerNode: (pageNumber: number, node: HTMLDivElement | null) => void;
}

const PdfPageSheet: React.FC<PdfPageSheetProps> = ({
  pdfDoc,
  pageNumber,
  isTargetPage,
  quoteToMatch,
  targetWidthPx,
  viewportEl,
  onHighlightStatus,
  registerNode,
}) => {
  const wrapperRef = useRef<HTMLDivElement | null>(null);
  const stageRef = useRef<HTMLDivElement | null>(null);
  const canvasRef = useRef<HTMLCanvasElement | null>(null);
  const textLayerRef = useRef<HTMLDivElement | null>(null);
  const [shouldRender, setShouldRender] = useState<boolean>(isTargetPage);
  const [rendered, setRendered] = useState<boolean>(false);

  const setRefs = useCallback(
    (node: HTMLDivElement | null) => {
      wrapperRef.current = node;
      registerNode(pageNumber, node);
    },
    [pageNumber, registerNode]
  );

  useEffect(() => {
    if (isTargetPage) {
      setShouldRender(true);
    }
  }, [isTargetPage]);

  useEffect(() => {
    const el = wrapperRef.current;
    if (!el || !viewportEl || shouldRender) return;
    const observer = new IntersectionObserver(
      (entries) => {
        if (entries.some((entry) => entry.isIntersecting)) {
          setShouldRender(true);
          observer.disconnect();
        }
      },
      { root: viewportEl, rootMargin: "420px 0px" }
    );
    observer.observe(el);
    return () => observer.disconnect();
  }, [viewportEl, shouldRender]);

  useEffect(() => {
    if (!shouldRender) return;
    let cancelled = false;
    let renderTask: pdfjsLib.RenderTask | null = null;

    async function drawPage() {
      const canvas = canvasRef.current;
      const textLayer = textLayerRef.current;
      const stage = stageRef.current;
      if (!canvas || !textLayer || !stage) return;

      try {
        const page = await pdfDoc.getPage(pageNumber);
        if (cancelled) return;

        const baseViewport = page.getViewport({ scale: 1 });
        const fitScale = Math.max(0.45, targetWidthPx / baseViewport.width);
        const viewport = page.getViewport({ scale: fitScale });
        const dpr = Math.min(window.devicePixelRatio || 1, 2);

        canvas.width = Math.floor(viewport.width * dpr);
        canvas.height = Math.floor(viewport.height * dpr);
        canvas.style.width = `${viewport.width}px`;
        canvas.style.height = `${viewport.height}px`;
        stage.style.width = `${viewport.width}px`;
        stage.style.height = `${viewport.height}px`;

        const ctx = canvas.getContext("2d");
        if (!ctx) return;
        ctx.setTransform(dpr, 0, 0, dpr, 0, 0);

        renderTask = page.render({ canvasContext: ctx, viewport });
        await renderTask.promise;
        if (cancelled) return;

        const textContent = await page.getTextContent();
        if (cancelled) return;

        textLayer.innerHTML = "";
        const items = (textContent.items as unknown[]).filter(
          (it): it is TextItemLike =>
            typeof it === "object" &&
            it !== null &&
            "str" in it &&
            "transform" in it
        );

        const spanEls: HTMLSpanElement[] = [];
        let compactAll = "";
        const charToSpan: number[] = [];

        items.forEach((item, idx) => {
          const tx = pdfjsLib.Util.transform(viewport.transform, item.transform);
          const fontHeight = Math.hypot(tx[2], tx[3]) || Math.abs(tx[0]) || 12;
          const span = document.createElement("span");
          span.textContent = item.str;
          span.style.left = `${tx[4]}px`;
          span.style.top = `${tx[5] - fontHeight}px`;
          span.style.fontSize = `${fontHeight}px`;
          if (item.width > 0) {
            span.style.width = `${item.width * fitScale}px`;
          }
          textLayer.appendChild(span);
          spanEls.push(span);

          const compactItem = toCompactAlnum(item.str);
          for (let c = 0; c < compactItem.length; c += 1) {
            compactAll += compactItem[c];
            charToSpan.push(idx);
          }
        });

        if (isTargetPage && quoteToMatch) {
          let matched = false;
          const target = toCompactAlnum(quoteToMatch);
          let startIdx = target.length >= 12 ? compactAll.indexOf(target) : -1;
          let matchLen = target.length;

          if (startIdx === -1 && target.length > 44) {
            const prefix = target.slice(0, 44);
            startIdx = compactAll.indexOf(prefix);
            matchLen = Math.min(target.length, compactAll.length - startIdx);
          }

          if (startIdx !== -1) {
            const hitSpans = new Set<number>();
            const endIdx = Math.min(compactAll.length, startIdx + matchLen);
            for (let pos = startIdx; pos < endIdx; pos += 1) {
              hitSpans.add(charToSpan[pos]);
            }
            let firstHitEl: HTMLSpanElement | null = null;
            hitSpans.forEach((spanIdx) => {
              const el = spanEls[spanIdx];
              if (el) {
                el.classList.add("pdf-quote-hit");
                if (!firstHitEl) firstHitEl = el;
              }
            });
            if (firstHitEl) {
              matched = true;
              const targetEl = firstHitEl as HTMLSpanElement;
              const prefersReduced = window.matchMedia(
                "(prefers-reduced-motion: reduce)"
              ).matches;
              targetEl.scrollIntoView({
                behavior: prefersReduced ? "auto" : "smooth",
                block: "center",
              });
            }
          }
          onHighlightStatus(matched ? "matched" : "failed");
        }

        if (!cancelled) {
          setRendered(true);
        }
      } catch {
        if (!cancelled && isTargetPage && quoteToMatch) {
          onHighlightStatus("failed");
        }
      }
    }

    drawPage();
    return () => {
      cancelled = true;
      if (renderTask) {
        try {
          renderTask.cancel();
        } catch {
          // Safe cleanup
        }
      }
    };
  }, [
    shouldRender,
    pdfDoc,
    pageNumber,
    isTargetPage,
    quoteToMatch,
    targetWidthPx,
    onHighlightStatus,
  ]);

  const estimatedA4Height = Math.round(targetWidthPx * (297 / 210));

  return (
    <div
      ref={setRefs}
      data-page-number={pageNumber}
      className={`pdf-a4-page-card${isTargetPage ? " is-evidence-page" : ""}`}
    >
      <div className="pdf-a4-page-meta">
        <span>Halaman {pageNumber} (A4)</span>
        {isTargetPage && (
          <span className="pdf-a4-target-tag">Halaman Bukti Sitasi</span>
        )}
      </div>
      <div
        ref={stageRef}
        className="pdf-page-stage"
        style={{
          width: `${targetWidthPx}px`,
          minHeight: rendered ? undefined : `${estimatedA4Height}px`,
        }}
      >
        <canvas ref={canvasRef} className="pdf-canvas" />
        <div ref={textLayerRef} className="pdf-text-layer" />
      </div>
    </div>
  );
};

export const PdfEvidenceInspector: React.FC<PdfEvidenceInspectorProps> = ({
  selection,
  evidences,
  bibliography,
  onSwitchSource,
  onClose,
}) => {
  const activeEvId = selection.evidenceIds[selection.activeIndex];
  const evidence = activeEvId ? evidences[activeEvId] : undefined;
  const bibEntry = evidence
    ? bibliography.find((b) => b.key === evidence.citekey)
    : undefined;

  const [pdfDoc, setPdfDoc] = useState<pdfjsLib.PDFDocumentProxy | null>(null);
  const [totalPages, setTotalPages] = useState<number>(0);
  const [currentPage, setCurrentPage] = useState<number>(evidence?.page ?? 1);
  const [zoom, setZoom] = useState<number>(1.0);
  const [viewportWidth, setViewportWidth] = useState<number>(560);
  const [status, setStatus] = useState<"loading" | "ready" | "error">("loading");
  const [errorMessage, setErrorMessage] = useState<string>("");
  const [highlightStatus, setHighlightStatus] =
    useState<HighlightStatus>("matching");
  const [retryToken, setRetryToken] = useState<number>(0);

  const loadedPdfUrlRef = useRef<string>("");
  const activeDocRef = useRef<pdfjsLib.PDFDocumentProxy | null>(null);
  const viewportRef = useRef<HTMLDivElement | null>(null);
  const pageNodesRef = useRef<Map<number, HTMLDivElement>>(new Map());
  const closeBtnRef = useRef<HTMLButtonElement | null>(null);

  const registerPageNode = useCallback(
    (pageNum: number, node: HTMLDivElement | null) => {
      if (node) {
        pageNodesRef.current.set(pageNum, node);
      } else {
        pageNodesRef.current.delete(pageNum);
      }
    },
    []
  );

  const scrollToPage = useCallback((pageNum: number, instant = false) => {
    const node = pageNodesRef.current.get(pageNum);
    if (!node) return;
    const prefersReduced = window.matchMedia(
      "(prefers-reduced-motion: reduce)"
    ).matches;
    node.scrollIntoView({
      behavior: instant || prefersReduced ? "auto" : "smooth",
      block: "start",
    });
    setCurrentPage(pageNum);
  }, []);

  useEffect(() => {
    const el = viewportRef.current;
    if (!el) return;
    const update = () => setViewportWidth(el.clientWidth);
    update();
    const ro = new ResizeObserver(update);
    ro.observe(el);
    return () => ro.disconnect();
  }, []);

  useEffect(() => {
    closeBtnRef.current?.focus();
  }, [selection.instanceId]);

  const pdfUrl = evidence ? withBaseUrl(`pdfs/${encodeURIComponent(evidence.pdf)}`) : "";

  useEffect(() => {
    if (!evidence || !pdfUrl) return;
    let cancelled = false;

    async function loadPdf() {
      setStatus("loading");
      setErrorMessage("");
      setHighlightStatus("matching");
      setCurrentPage(evidence!.page);

      try {
        if (activeDocRef.current && loadedPdfUrlRef.current === pdfUrl) {
          setPdfDoc(activeDocRef.current);
          setTotalPages(activeDocRef.current.numPages);
          setStatus("ready");
          requestAnimationFrame(() => scrollToPage(evidence!.page, true));
          return;
        }

        if (activeDocRef.current) {
          await activeDocRef.current.destroy();
          activeDocRef.current = null;
        }

        const loadingTask = pdfjsLib.getDocument(pdfUrl);
        const loaded = await loadingTask.promise;
        if (cancelled) {
          await loaded.destroy();
          return;
        }
        activeDocRef.current = loaded;
        loadedPdfUrlRef.current = pdfUrl;
        setPdfDoc(loaded);
        setTotalPages(loaded.numPages);
        setStatus("ready");
        requestAnimationFrame(() => scrollToPage(evidence!.page, true));
      } catch (err) {
        if (!cancelled) {
          setStatus("error");
          setErrorMessage(
            err instanceof Error
              ? err.message
              : "Gagal memuat berkas PDF lokal."
          );
        }
      }
    }

    loadPdf();
    return () => {
      cancelled = true;
    };
  }, [evidence, pdfUrl, retryToken, scrollToPage]);

  // Track visible page number while user scrolls through separated A4 PDF sheets
  useEffect(() => {
    const vp = viewportRef.current;
    if (!vp || status !== "ready" || totalPages === 0) return;

    const handleScroll = () => {
      const vpTop = vp.getBoundingClientRect().top + 80;
      let closestPage = currentPage;
      let minDist = Infinity;
      pageNodesRef.current.forEach((node, pg) => {
        const dist = Math.abs(node.getBoundingClientRect().top - vpTop);
        if (dist < minDist) {
          minDist = dist;
          closestPage = pg;
        }
      });
      setCurrentPage(closestPage);
    };

    vp.addEventListener("scroll", handleScroll, { passive: true });
    return () => vp.removeEventListener("scroll", handleScroll);
  }, [status, totalPages, currentPage]);

  useEffect(() => {
    return () => {
      if (activeDocRef.current) {
        activeDocRef.current.destroy();
        activeDocRef.current = null;
      }
    };
  }, []);

  if (!evidence) {
    return (
      <aside className="evidence-pane" aria-label="Inspektor Bukti Sitasi PDF">
        <div className="evidence-header">
          <div className="evidence-top-row">
            <h2 className="evidence-paper-title">Bukti Sitasi Tidak Ditemukan</h2>
            <button type="button" className="toolbar-btn" onClick={onClose}>
              Tutup
            </button>
          </div>
        </div>
        <div className="pdf-viewport">
          <div className="state-card is-error">
            <h3 className="state-title">ID bukti tidak terdaftar</h3>
            <p className="state-desc">
              Jalankan skrip verifikasi sitasi untuk memastikan citations-evidence.json sinkron dengan LaTeX.
            </p>
          </div>
        </div>
      </aside>
    );
  }

  const baseFitWidth = Math.min(794, Math.max(280, viewportWidth - 40));
  const targetWidthPx = Math.round(baseFitWidth * zoom);
  const pageNumbers = Array.from({ length: totalPages }, (_, i) => i + 1);

  return (
    <>
      <div className="evidence-backdrop" onClick={onClose} aria-hidden="true" />
      <aside
        className="evidence-pane"
        role="complementary"
        aria-label="Inspektor Bukti Sitasi PDF"
      >
        <div className="evidence-header">
          <div className="evidence-top-row">
            <div>
              <span className="evidence-label">
                Bukti PDF • Halaman {evidence.page}
                {evidence.section ? ` • ${evidence.section}` : ""}
              </span>
              <h2 className="evidence-paper-title">
                {bibEntry?.title || evidence.pdf}
              </h2>
              <p className="evidence-paper-meta">
                {bibEntry?.author ? `${bibEntry.author}` : evidence.citekey}
                {bibEntry?.year ? ` (${bibEntry.year})` : ""}
                {bibEntry?.journal ? ` • ${bibEntry.journal}` : ""}
                {bibEntry?.title ? ` • ${evidence.pdf}` : ""}
              </p>
            </div>
            <button
              ref={closeBtnRef}
              type="button"
              className="toolbar-btn"
              onClick={onClose}
              aria-label="Tutup panel bukti PDF dan kembalikan dokumen ke tengah"
            >
              Tutup
            </button>
          </div>

          {selection.evidenceIds.length > 1 && (
            <div
              className="evidence-source-tabs"
              role="tablist"
              aria-label="Pilih sumber PDF pada sitasi ini"
            >
              {selection.evidenceIds.map((evId, idx) => {
                const ev = evidences[evId];
                const b = ev
                  ? bibliography.find((item) => item.key === ev.citekey)
                  : undefined;
                const isSelected = idx === selection.activeIndex;
                return (
                  <button
                    key={evId}
                    type="button"
                    role="tab"
                    aria-selected={isSelected}
                    className={`evidence-source-tab${isSelected ? " is-active" : ""}`}
                    onClick={() => onSwitchSource(idx)}
                  >
                    {b?.harvardShort ?? ev?.citekey ?? evId} (Hal. {ev?.page ?? "?"})
                  </button>
                );
              })}
            </div>
          )}

          <div className="evidence-quote-box">
            <div className="evidence-quote-meta">
              <span>Kutipan Verbatim Terverifikasi</span>
              <span>
                {highlightStatus === "matched"
                  ? `Tersorot di text layer (Hal. ${evidence.page})`
                  : highlightStatus === "failed"
                    ? `Sorotan text layer tidak cocok (Hal. ${evidence.page})`
                    : `Mencocokkan text layer Hal. ${evidence.page}...`}
              </span>
            </div>
            &ldquo;{evidence.quote}&rdquo;
            {highlightStatus === "failed" && (
              <p className="evidence-highlight-warning" role="status">
                Pencocokan otomatis text layer PDF.js gagal menyorot kutipan ini pada halaman {evidence.page}. Periksa kutipan secara manual pada halaman target di bawah.
              </p>
            )}
          </div>
        </div>

        <div className="pdf-controls-bar">
          <div className="pdf-controls-group">
            <button
              type="button"
              className="pdf-ctrl-btn"
              disabled={currentPage <= 1 || status !== "ready"}
              onClick={() => scrollToPage(Math.max(1, currentPage - 1))}
              aria-label="Gulir ke halaman PDF sebelumnya"
            >
              Sebelumnya
            </button>
            <span className="pdf-page-indicator" aria-live="polite">
              Hal. {currentPage} / {totalPages || "?"}
            </span>
            <button
              type="button"
              className="pdf-ctrl-btn"
              disabled={(totalPages > 0 && currentPage >= totalPages) || status !== "ready"}
              onClick={() => scrollToPage(Math.min(totalPages, currentPage + 1))}
              aria-label="Gulir ke halaman PDF berikutnya"
            >
              Berikutnya
            </button>
            {currentPage !== evidence.page && (
              <button
                type="button"
                className="pdf-ctrl-btn"
                onClick={() => scrollToPage(evidence.page)}
              >
                Ke Hal. {evidence.page}
              </button>
            )}
          </div>

          <div className="pdf-controls-group">
            <button
              type="button"
              className="pdf-ctrl-btn"
              disabled={zoom <= 0.7}
              onClick={() => setZoom((z) => Math.max(0.7, Number((z - 0.15).toFixed(2))))}
              aria-label="Perkecil tampilan halaman PDF"
            >
              -
            </button>
            <span className="pdf-page-indicator">{Math.round(zoom * 100)}%</span>
            <button
              type="button"
              className="pdf-ctrl-btn"
              disabled={zoom >= 1.75}
              onClick={() => setZoom((z) => Math.min(1.75, Number((z + 0.15).toFixed(2))))}
              aria-label="Perbesar tampilan halaman PDF"
            >
              +
            </button>
            <a
              href={`${pdfUrl}#page=${currentPage}`}
              target="_blank"
              rel="noreferrer"
              className="pdf-ctrl-btn"
            >
              Buka PDF
            </a>
          </div>
        </div>

        <div
          ref={viewportRef}
          className="pdf-viewport"
          tabIndex={0}
          aria-label="Daftar halaman A4 PDF sumber"
        >
          {status === "loading" && (
            <div className="state-card" role="status" aria-live="polite">
              <p className="state-title">Memuat berkas PDF sumber (Halaman {evidence.page})...</p>
              <p className="state-desc">{evidence.pdf}</p>
            </div>
          )}

          {status === "error" && (
            <div className="state-card is-error" role="alert">
              <h3 className="state-title">Gagal memuat PDF sumber</h3>
              <p className="state-desc">
                {errorMessage}. Pastikan berkas {evidence.pdf} tersedia di articles/proposal/ dan sudah disinkronkan lewat npm run sync.
              </p>
              <button
                type="button"
                className="toolbar-btn"
                onClick={() => setRetryToken((t) => t + 1)}
              >
                Coba Muat Ulang
              </button>
            </div>
          )}

          {status === "ready" && pdfDoc && (
            <div className="pdf-a4-stack">
              {pageNumbers.map((pgNum) => (
                <PdfPageSheet
                  key={`${pdfUrl}-${pgNum}`}
                  pdfDoc={pdfDoc}
                  pageNumber={pgNum}
                  isTargetPage={pgNum === evidence.page}
                  quoteToMatch={pgNum === evidence.page ? evidence.quote : null}
                  targetWidthPx={targetWidthPx}
                  viewportEl={viewportRef.current}
                  onHighlightStatus={setHighlightStatus}
                  registerNode={registerPageNode}
                />
              ))}
            </div>
          )}
        </div>
      </aside>
    </>
  );
};
