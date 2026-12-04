import { resolveSectionForPage } from "../api/revisionApi";
import type { HighlightRect, PendingHighlightDraft, SyncedDocument } from "../types";

export interface PdfTextBox {
  str: string;
  left: number;
  top: number;
  width: number;
  height: number;
}

/** Merge tiny per-span DOMRects on the same visual line into clean normalized highlight boxes. */
export function normalizeRangeToStageRects(range: Range, stageRect: DOMRect): HighlightRect[] {
  if (stageRect.width <= 0 || stageRect.height <= 0) return [];
  const rawRects: HighlightRect[] = [];

  for (const r of Array.from(range.getClientRects())) {
    const interLeft = Math.max(r.left, stageRect.left);
    const interTop = Math.max(r.top, stageRect.top);
    const interRight = Math.min(r.right, stageRect.right);
    const interBottom = Math.min(r.bottom, stageRect.bottom);
    const w = interRight - interLeft;
    const h = interBottom - interTop;
    if (w < 2 || h < 2) continue;

    rawRects.push({
      left: (interLeft - stageRect.left) / stageRect.width,
      top: (interTop - stageRect.top) / stageRect.height,
      width: w / stageRect.width,
      height: h / stageRect.height,
    });
  }

  if (rawRects.length === 0) return [];

  rawRects.sort((a, b) => (Math.abs(a.top - b.top) < 0.008 ? a.left - b.left : a.top - b.top));

  const merged: HighlightRect[] = [];
  for (const cur of rawRects) {
    const prev = merged[merged.length - 1];
    if (
      prev &&
      Math.abs(prev.top - cur.top) < 0.009 &&
      Math.abs(prev.height - cur.height) < 0.015 &&
      cur.left <= prev.left + prev.width + 0.018
    ) {
      const right = Math.max(prev.left + prev.width, cur.left + cur.width);
      const bottom = Math.max(prev.top + prev.height, cur.top + cur.height);
      prev.left = Math.min(prev.left, cur.left);
      prev.top = Math.min(prev.top, cur.top);
      prev.width = right - prev.left;
      prev.height = bottom - prev.top;
    } else {
      merged.push({ ...cur });
    }
  }
  return merged;
}

/** Extract PDF text items overlapping a normalized area drag rectangle. */
export function extractTextInArea(
  boxes: PdfTextBox[],
  stageWidth: number,
  stageHeight: number,
  area: HighlightRect
): string {
  if (stageWidth <= 0 || stageHeight <= 0 || boxes.length === 0) return "";
  const hits: Array<{ str: string; top: number; left: number }> = [];

  for (const box of boxes) {
    const bx1 = box.left / stageWidth;
    const by1 = box.top / stageHeight;
    const bx2 = (box.left + box.width) / stageWidth;
    const by2 = (box.top + box.height) / stageHeight;
    const cx = (bx1 + bx2) / 2;
    const cy = (by1 + by2) / 2;

    const insideCenter =
      cx >= area.left &&
      cx <= area.left + area.width &&
      cy >= area.top &&
      cy <= area.top + area.height;
    if (insideCenter && box.str.trim()) {
      hits.push({ str: box.str, top: by1, left: bx1 });
    }
  }

  hits.sort((a, b) => (Math.abs(a.top - b.top) < 0.008 ? a.left - b.left : a.top - b.top));
  return hits
    .map((h) => h.str)
    .join(" ")
    .replace(/\s+/g, " ")
    .trim();
}

export function buildPendingDraftFromSelection(
  doc: SyncedDocument,
  pageNumber: number,
  textLayerEl: HTMLElement,
  stageEl: HTMLElement
): PendingHighlightDraft | null {
  const sel = window.getSelection();
  if (!sel || sel.isCollapsed || sel.rangeCount === 0) return null;
  const range = sel.getRangeAt(0);
  if (
    !textLayerEl.contains(range.startContainer) &&
    !textLayerEl.contains(range.endContainer)
  ) {
    return null;
  }

  const quotedText = sel.toString().replace(/\s+/g, " ").trim();
  if (!quotedText) return null;

  const stageRect = stageEl.getBoundingClientRect();
  const rects = normalizeRangeToStageRects(range, stageRect);
  if (rects.length === 0) return null;

  const bounding = range.getBoundingClientRect();
  const sec = resolveSectionForPage(doc, pageNumber);

  return {
    page: pageNumber,
    mode: "text",
    rects,
    quotedText,
    sectionId: sec.sectionId,
    sectionLabel: sec.sectionLabel,
    anchorClientX: Math.min(window.innerWidth - 180, Math.max(16, bounding.left + bounding.width / 2)),
    anchorClientY: Math.min(window.innerHeight - 64, Math.max(72, bounding.bottom + 8)),
  };
}
