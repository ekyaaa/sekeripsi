import * as pdfjsLib from "pdfjs-dist";
import React, { useEffect, useRef, useState } from "react";
import type { SyncedDocument } from "../types";
import { withBaseUrl } from "../utils/assetUrl";

interface SnapshotComparePaneProps {
  liveDoc: SyncedDocument;
  initialPage: number;
  onClose: () => void;
}

export const SnapshotComparePane: React.FC<SnapshotComparePaneProps> = ({
  liveDoc,
  initialPage,
  onClose,
}) => {
  const [pdfDoc, setPdfDoc] = useState<pdfjsLib.PDFDocumentProxy | null>(null);
  const [numPages, setNumPages] = useState<number>(liveDoc.pdfOverlay?.totalPages ?? 0);
  const [pageNum, setPageNum] = useState<number>(Math.max(1, initialPage));
  const [errorMsg, setErrorMsg] = useState<string | null>(null);
  const canvasRef = useRef<HTMLCanvasElement | null>(null);
  const viewportRef = useRef<HTMLDivElement | null>(null);

  const rawUrl = liveDoc.meta.compiledPdfUrl;
  const pdfUrl = rawUrl
    ? withBaseUrl(
        `${rawUrl}?v=${encodeURIComponent(
          `${liveDoc.sourceHash}-${liveDoc.pdfOverlay?.totalPages ?? 0}`
        )}`
      )
    : null;

  useEffect(() => {
    setPageNum((prev) => Math.max(1, Math.min(numPages || initialPage, initialPage || prev)));
  }, [initialPage, numPages]);

  useEffect(() => {
    if (!pdfUrl) {
      setErrorMsg("PDF Live Build belum tersedia.");
      return;
    }
    let cancelled = false;
    setErrorMsg(null);
    const task = pdfjsLib.getDocument(pdfUrl);
    task.promise
      .then((loaded) => {
        if (cancelled) {
          loaded.destroy();
          return;
        }
        setPdfDoc(loaded);
        setNumPages(loaded.numPages);
        setPageNum((p) => Math.max(1, Math.min(loaded.numPages, p)));
      })
      .catch(() => {
        if (!cancelled) setErrorMsg("Gagal memuat PDF Live Build.");
      });
    return () => {
      cancelled = true;
      task.destroy().catch(() => {});
    };
  }, [pdfUrl]);

  useEffect(() => {
    if (!pdfDoc) return;
    let cancelled = false;
    let renderTask: pdfjsLib.RenderTask | null = null;

    async function renderPage() {
      const canvas = canvasRef.current;
      const vpEl = viewportRef.current;
      if (!canvas || !vpEl || !pdfDoc) return;
      const safePage = Math.max(1, Math.min(pdfDoc.numPages, pageNum));
      const page = await pdfDoc.getPage(safePage);
      if (cancelled) return;
      const base = page.getViewport({ scale: 1 });
      const targetWidth = Math.max(260, Math.min(720, vpEl.clientWidth - 32));
      const viewport = page.getViewport({ scale: targetWidth / base.width });
      const dpr = Math.min(window.devicePixelRatio || 1, 2);

      canvas.width = Math.floor(viewport.width * dpr);
      canvas.height = Math.floor(viewport.height * dpr);
      canvas.style.width = `${viewport.width}px`;
      canvas.style.height = `${viewport.height}px`;

      const ctx = canvas.getContext("2d");
      if (!ctx) return;
      renderTask = page.render({
        canvasContext: ctx,
        viewport,
        transform: dpr !== 1 ? [dpr, 0, 0, dpr, 0, 0] : undefined,
      });
      await renderTask.promise;
    }

    renderPage().catch(() => {});
    return () => {
      cancelled = true;
      renderTask?.cancel();
    };
  }, [pdfDoc, pageNum]);

  return (
    <>
      <div className="evidence-backdrop" onClick={onClose} aria-hidden="true" />
      <aside className="evidence-pane" role="region" aria-label="Perbandingan Live Build Terbaru">
        <div className="evidence-header">
          <div className="evidence-top-row">
            <div>
              <span className="evidence-label">LIVE BUILD TERBARU (#{liveDoc.sourceHash.slice(0, 8)})</span>
              <h2 className="evidence-paper-title">{liveDoc.meta.shortTitle}</h2>
            </div>
            <button type="button" className="toolbar-btn" onClick={onClose}>
              Tutup
            </button>
          </div>
        </div>

        <div className="pdf-controls-bar">
          <div className="pdf-controls-group">
            <button
              type="button"
              className="pdf-ctrl-btn"
              disabled={pageNum <= 1}
              onClick={() => setPageNum((p) => Math.max(1, p - 1))}
            >
              Sebelumnya
            </button>
            <span className="pdf-page-indicator">
              Hal. {pageNum} / {numPages || "?"}
            </span>
            <button
              type="button"
              className="pdf-ctrl-btn"
              disabled={numPages === 0 || pageNum >= numPages}
              onClick={() => setPageNum((p) => Math.min(numPages, p + 1))}
            >
              Berikutnya
            </button>
          </div>
        </div>

        <div ref={viewportRef} className="pdf-viewport">
          {errorMsg ? (
            <div className="state-card" role="alert">
              <p className="state-title">{errorMsg}</p>
            </div>
          ) : (
            <div className="pdf-page-stage">
              <canvas ref={canvasRef} className="pdf-canvas" />
            </div>
          )}
        </div>
      </aside>
    </>
  );
};
