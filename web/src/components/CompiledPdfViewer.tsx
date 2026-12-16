import * as pdfjsLib from "pdfjs-dist";
import React, { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { resolveSectionForPage } from "../api/revisionApi";
import { getCategoryShortLabel, getStatusLabel } from "../constants/revisions";
import type {
  ActiveCitationSelection,
  BibEntry,
  HighlightRect,
  PdfBibEntryAnchor,
  PdfCitationHotspot,
  PdfInternalLink,
  PendingHighlightDraft,
  RevisionBackendMode,
  RevisionHighlightRecord,
  SnapshotRecord,
  SyncedDocument,
} from "../types";
import { withBaseUrl } from "../utils/assetUrl";
import {
  buildPendingDraftFromSelection,
  extractTextInArea,
} from "../utils/pdfSelection";

const pdfWorkerUrl = new URL(
  "pdfjs-dist/build/pdf.worker.min.mjs",
  import.meta.url
);
pdfWorkerUrl.searchParams.set("mime", "js");
pdfjsLib.GlobalWorkerOptions.workerSrc = pdfWorkerUrl.toString();

export interface PdfJumpRequest {
  page: number;
  topRatio?: number | null;
  seq: number;
}

interface CompiledPdfViewerProps {
  doc: SyncedDocument;
  activeSnapshot: SnapshotRecord | null;
  snapshots: SnapshotRecord[];
  revisionHighlights: RevisionHighlightRecord[];
  activeHighlightId: string | null;
  revisionMode: RevisionBackendMode;
  compareLiveOpen: boolean;
  activeSelection: ActiveCitationSelection | null;
  jumpRequest: PdfJumpRequest | null;
  onSelectCitation: (instanceId: string, evidenceIds: string[]) => void;
  onFallbackHtml: () => void;
  onSwitchSnapshot: (snapshotId: string | null) => void;
  onPinSnapshot: () => void;
  onToggleCompareLive: () => void;
  onOpenComposer: (draft: PendingHighlightDraft) => void;
  onSelectHighlight: (highlightId: string) => void;
}

interface TextBox {
  str: string;
  left: number;
  top: number;
  width: number;
  height: number;
}

interface ExpandedRect {
  left: number;
  top: number;
  width: number;
  height: number;
}

function normalizeForMatch(text: string): string {
  let out = "";
  for (let i = 0; i < text.length; i += 1) {
    const ch = text[i];
    if (ch === "\u2018" || ch === "\u2019" || ch === "\u2032") {
      out += "'";
    } else {
      const stripped = ch.normalize("NFD").replace(/[\u0300-\u036f]/g, "");
      out += stripped.length > 0 ? stripped[0].toLowerCase() : ch.toLowerCase();
    }
  }
  return out;
}

type MeasurePrefixRatioFn = (str: string, charIdx: number, fontPx: number) => number;

let sharedMeasureCtx: CanvasRenderingContext2D | null | undefined;

function getMeasureContext(): CanvasRenderingContext2D | null {
  if (sharedMeasureCtx !== undefined) return sharedMeasureCtx;
  if (typeof document === "undefined") {
    sharedMeasureCtx = null;
    return null;
  }
  const c = document.createElement("canvas");
  sharedMeasureCtx = c.getContext("2d");
  return sharedMeasureCtx;
}

function measurePrefixRatio(str: string, charIdx: number, fontPx: number): number {
  if (charIdx <= 0 || str.length === 0) return 0;
  if (charIdx >= str.length) return 1;
  const ctx = getMeasureContext();
  if (ctx) {
    ctx.font = `${Math.max(8, fontPx)}px "Liberation Serif", "Times New Roman", serif`;
    const total = ctx.measureText(str).width;
    if (total > 0) {
      const part = ctx.measureText(str.slice(0, charIdx)).width;
      return Math.max(0, Math.min(1, part / total));
    }
  }
  return charIdx / str.length;
}

function charIndexAtPx(
  item: TextBox,
  targetPx: number,
  fontPx: number,
  measureRatio: MeasurePrefixRatioFn
): number {
  if (item.width <= 0 || item.str.length === 0) return 0;
  if (targetPx <= item.left) return 0;
  if (targetPx >= item.left + item.width) return item.str.length;
  const targetRatio = (targetPx - item.left) / item.width;
  let bestIdx = 0;
  let bestDiff = Math.abs(targetRatio);
  for (let i = 1; i <= item.str.length; i += 1) {
    const r = measureRatio(item.str, i, fontPx);
    const diff = Math.abs(r - targetRatio);
    if (diff < bestDiff) {
      bestDiff = diff;
      bestIdx = i;
    }
  }
  return bestIdx;
}

function getPrimarySurname(entry: BibEntry | undefined): string {
  if (!entry) return "";
  const shortLabel = entry.harvardShort || "";
  if (shortLabel) {
    const beforeComma = shortLabel.split(",")[0].trim();
    const cleaned = beforeComma
      .replace(/\\"/g, "")
      .replace(/\bet\s+al\.?/i, "")
      .split("&")[0]
      .trim();
    const parts = cleaned.split(/\s+/).filter(Boolean);
    if (parts.length > 0) return parts[parts.length - 1];
  }
  const rawAuthor = entry.author || "";
  const firstPerson = rawAuthor.split(/\s+and\s+/i)[0]?.trim() || "";
  if (firstPerson.includes(",")) {
    return firstPerson.split(",")[0].replace(/\\"/g, "").trim();
  }
  const tokens = firstPerson.replace(/\\"/g, "").split(/\s+/).filter(Boolean);
  return tokens[tokens.length - 1] || "";
}

function findStartPxInLine(
  lineBoxes: TextBox[],
  needleNorm: string,
  fontPx: number,
  measureRatio: MeasurePrefixRatioFn,
  stopBeforeLeft?: number
): { leftPx: number; trailing: string } | null {
  for (let i = lineBoxes.length - 1; i >= 0; i -= 1) {
    const item = lineBoxes[i];
    if (stopBeforeLeft !== undefined && item.left >= stopBeforeLeft + 2) continue;
    const maxCharIdx =
      stopBeforeLeft !== undefined && item.left + item.width > stopBeforeLeft + 2 && item.width > 0
        ? Math.min(item.str.length, charIndexAtPx(item, stopBeforeLeft, fontPx, measureRatio) + 1)
        : item.str.length;
    const searchable = item.str.slice(0, maxCharIdx);
    const searchableNorm = normalizeForMatch(searchable);
    const idx = searchableNorm.lastIndexOf(needleNorm);
    if (idx !== -1) {
      const trailingInItem = searchable.slice(idx + needleNorm.length);
      const between =
        trailingInItem +
        lineBoxes
          .slice(i + 1)
          .filter((b) => stopBeforeLeft === undefined || b.left < stopBeforeLeft)
          .map((b) => b.str)
          .join("");
      if (between.includes(";")) {
        return null;
      }
      let candidateLeft = item.left + item.width * measureRatio(item.str, idx, fontPx);
      const prefix = searchable.slice(0, idx);
      const parenOrInitial = prefix.match(/(?:\(\s*(?:[A-Z]\.\s*)?|[A-Z]\.\s*)$/);
      if (parenOrInitial && item.str.length > 0) {
        const adjIdx = idx - parenOrInitial[0].length;
        candidateLeft = item.left + item.width * measureRatio(item.str, adjIdx, fontPx);
      } else if (i > 0) {
        const prev = lineBoxes[i - 1];
        const prevTrim = prev.str.trim();
        if (/(?:\(|[A-Z]\.)$/.test(prevTrim)) {
          const m = prev.str.match(/(?:\(\s*(?:[A-Z]\.\s*)?|[A-Z]\.\s*)$/);
          if (m && prev.str.length > 0) {
            const prevAdjIdx = prev.str.length - m[0].length;
            candidateLeft = prev.left + prev.width * measureRatio(prev.str, prevAdjIdx, fontPx);
          } else {
            candidateLeft = prev.left;
          }
          if (i > 1 && /^[A-Z]\.$/.test(prevTrim) && lineBoxes[i - 2].str.trim().endsWith("(")) {
            const prev2 = lineBoxes[i - 2];
            const pIdx = prev2.str.lastIndexOf("(");
            if (pIdx !== -1 && prev2.str.length > 0) {
              candidateLeft = prev2.left + prev2.width * measureRatio(prev2.str, pIdx, fontPx);
            }
          }
        }
      }
      return { leftPx: candidateLeft, trailing: between };
    }
    if (searchable.includes(";")) {
      return null;
    }
  }
  return null;
}

function expandCitationRectsFromTextBoxes(
  cite: PdfCitationHotspot,
  viewportWidth: number,
  viewportHeight: number,
  rawBoxes: TextBox[],
  surname: string,
  measureRatio: MeasurePrefixRatioFn = measurePrefixRatio
): ExpandedRect[] {
  const boxes = rawBoxes.filter((b) => b.str.trim().length > 0);
  const baseLeft = cite.left * viewportWidth;
  const baseTop = cite.top * viewportHeight;
  const baseWidth = Math.max(18, cite.width * viewportWidth);
  const baseHeight = Math.max(13, cite.height * viewportHeight);
  let baseRight = baseLeft + baseWidth;

  const lineTol = Math.max(6, baseHeight * 0.72);
  // Table column separation is >= 2*\tabcolsep + rule (~15.8px at default width), whereas inline spans stay close
  const colGapTol = Math.max(14, baseHeight * 0.95);

  let hitIdx = -1;
  let bestOverlap = -1;
  for (let i = 0; i < boxes.length; i += 1) {
    const b = boxes[i];
    if (Math.abs(b.top - baseTop) > lineTol) continue;
    const overlap = Math.min(b.left + b.width, baseRight + 2) - Math.max(b.left, baseLeft - 2);
    if (overlap > bestOverlap) {
      bestOverlap = overlap;
      hitIdx = i;
    }
  }

  // Include an immediately trailing closing parenthesis after the linked year when present
  if (hitIdx >= 0) {
    const hb = boxes[hitIdx];
    const fontPx = hb.height / 1.12;
    let bestYearEnd = -1;
    let bestYearDist = Infinity;
    const yearRe = /\b\d{4}[a-z]?\b/g;
    let ym: RegExpExecArray | null = yearRe.exec(hb.str);
    while (ym !== null) {
      const yStartPx = hb.left + hb.width * measureRatio(hb.str, ym.index, fontPx);
      const dist = Math.abs(yStartPx - baseLeft);
      if (dist < bestYearDist) {
        bestYearDist = dist;
        bestYearEnd = ym.index + ym[0].length;
      }
      ym = yearRe.exec(hb.str);
    }
    if (bestYearEnd !== -1) {
      if (bestYearEnd < hb.str.length && hb.str[bestYearEnd] === ")") {
        const parenRightPx = hb.left + hb.width * measureRatio(hb.str, bestYearEnd + 1, fontPx);
        baseRight = Math.max(baseRight, parenRightPx);
      } else if (bestYearEnd === hb.str.length && hitIdx + 1 < boxes.length) {
        const nb = boxes[hitIdx + 1];
        if (
          Math.abs(nb.top - hb.top) <= lineTol &&
          nb.left - (hb.left + hb.width) <= 4 &&
          nb.str.startsWith(")")
        ) {
          baseRight = Math.max(baseRight, nb.left + nb.width * measureRatio(nb.str, 1, fontPx));
        }
      }
    }
  }

  const defaultRect: ExpandedRect = {
    left: Math.max(0, baseLeft - 2),
    top: Math.max(0, baseTop - 1),
    width: baseRight - baseLeft + 4,
    height: baseHeight + 2,
  };

  if (!surname || hitIdx < 0) {
    return [defaultRect];
  }

  const hitBox = boxes[hitIdx];
  const hitTop = hitBox.top;
  const fontPx = hitBox.height / 1.12;

  // Walk backward in PDF stream order to stay inside the current table cell or paragraph line
  let firstCurIdx = hitIdx;
  const curLineBoxes: TextBox[] = [hitBox];
  let curLeftEdge = hitBox.left;
  for (let k = hitIdx - 1; k >= 0; k -= 1) {
    const b = boxes[k];
    if (Math.abs(b.top - hitTop) > lineTol) break;
    if (b.left > curLeftEdge + 2) break;
    if (curLeftEdge - (b.left + b.width) > colGapTol) break;
    curLineBoxes.unshift(b);
    curLeftEdge = Math.min(curLeftEdge, b.left);
    firstCurIdx = k;
  }

  const maxLookback = Math.min(260, viewportWidth * 0.42);
  const needleNorm = normalizeForMatch(surname);

  // 1) Try same-line match inside the current cell/flow
  const sameLineMatch = findStartPxInLine(curLineBoxes, needleNorm, fontPx, measureRatio, baseLeft);
  if (
    sameLineMatch &&
    sameLineMatch.leftPx < baseLeft &&
    baseRight - sameLineMatch.leftPx <= maxLookback + baseWidth
  ) {
    return [
      {
        left: Math.max(0, sameLineMatch.leftPx - 2),
        top: Math.max(0, baseTop - 1),
        width: Math.min(viewportWidth - sameLineMatch.leftPx + 2, baseRight - sameLineMatch.leftPx + 4),
        height: baseHeight + 2,
      },
    ];
  }

  // 2) Wrapped across 2 lines within the same cell/flow: inspect only curLineBoxes before the year
  const beforeYearBoxes = curLineBoxes.filter((b) => b.left < baseLeft - 1);
  const lowerPrefixParts: string[] = [];
  for (const b of beforeYearBoxes) {
    if (b.left + b.width > baseLeft + 2 && b.width > 0) {
      const cut = charIndexAtPx(b, baseLeft, fontPx, measureRatio);
      lowerPrefixParts.push(b.str.slice(0, cut));
    } else {
      lowerPrefixParts.push(b.str);
    }
  }
  const lowerPrefix = lowerPrefixParts.join(" ").trim();

  // Allow narrative wraps ending with '(' right before the year (e.g. "Wang et al." / "(2023)"), reject other '(' or ';'
  const openParenCount = (lowerPrefix.match(/\(/g) || []).length;
  const hasDisallowedParen =
    openParenCount > 1 || (openParenCount === 1 && !lowerPrefix.endsWith("("));
  if (lowerPrefix.includes(";") || hasDisallowedParen || lowerPrefix.length > 34) {
    return [defaultRect];
  }

  const lowerLeft = beforeYearBoxes.length > 0 ? beforeYearBoxes[0].left : baseLeft;
  const lowerRect: ExpandedRect = {
    left: Math.max(0, lowerLeft - 2),
    top: Math.max(0, baseTop - 1),
    width: Math.min(viewportWidth - lowerLeft + 2, baseRight - lowerLeft + 4),
    height: baseHeight + 2,
  };

  // Locate the immediately preceding line in stream order so multi-column tables never bleed across columns
  const prevEndIdx = firstCurIdx - 1;
  if (prevEndIdx < 0) {
    return [defaultRect];
  }

  const minLineStep = baseHeight * 0.72;
  const maxLineStep = baseHeight * 2.6;
  const prevEndBox = boxes[prevEndIdx];
  const lineStep = hitTop - prevEndBox.top;
  if (lineStep < minLineStep || lineStep > maxLineStep) {
    return [defaultRect];
  }

  const prevLineTop = prevEndBox.top;
  const prevLineBoxes: TextBox[] = [prevEndBox];
  let prevLeftEdge = prevEndBox.left;
  for (let k = prevEndIdx - 1; k >= 0; k -= 1) {
    const b = boxes[k];
    if (Math.abs(b.top - prevLineTop) > lineTol) break;
    if (b.left > prevLeftEdge + 2) break;
    if (prevLeftEdge - (b.left + b.width) > colGapTol) break;
    prevLineBoxes.unshift(b);
    prevLeftEdge = Math.min(prevLeftEdge, b.left);
  }

  const prevLineLeft = prevLineBoxes[0].left;
  const prevLineRight = Math.max(...prevLineBoxes.map((b) => b.left + b.width));
  const prevLineHeight = Math.max(baseHeight, ...prevLineBoxes.map((b) => b.height));

  if (prevLineRight < curLeftEdge - baseHeight || prevLineLeft > baseRight + maxLookback) {
    return [defaultRect];
  }

  // 2a) Full surname on the preceding line of the same cell/flow
  let upperStartPx: number | null = null;
  const prevFullMatch = findStartPxInLine(prevLineBoxes, needleNorm, fontPx, measureRatio);
  if (prevFullMatch && prevFullMatch.trailing.trim().length <= 45) {
    upperStartPx = prevFullMatch.leftPx;
  }

  // 2b) Hyphenated surname split across lines (e.g., "(Srivas-" + "tava et al., 2026)")
  if (upperStartPx === null) {
    const lastBox = prevLineBoxes[prevLineBoxes.length - 1];
    const lastTrim = lastBox.str.trimEnd();
    if (lastTrim.endsWith("-") || lastTrim.endsWith("\u00ad")) {
      const noHyphen = lastTrim.slice(0, -1);
      const tailWordMatch = noHyphen.match(/([A-Za-z\u00C0-\u024F'\u2019]+)$/);
      const lowerLeadMatch = lowerPrefix.match(/^([A-Za-z\u00C0-\u024F'\u2019]+)/);
      if (tailWordMatch && lowerLeadMatch) {
        const joined = normalizeForMatch(tailWordMatch[1] + lowerLeadMatch[1]);
        if (joined === needleNorm || joined.startsWith(needleNorm)) {
          const tailNorm = normalizeForMatch(tailWordMatch[1]);
          const hyphenMatch = findStartPxInLine(prevLineBoxes, tailNorm, fontPx, measureRatio);
          if (hyphenMatch) {
            upperStartPx = hyphenMatch.leftPx;
          }
        }
      }
    }
  }

  if (upperStartPx !== null && prevLineRight - upperStartPx > 6) {
    const upperRect: ExpandedRect = {
      left: Math.max(0, upperStartPx - 2),
      top: Math.max(0, prevLineTop - 1),
      width: Math.min(viewportWidth - upperStartPx + 2, prevLineRight - upperStartPx + 4),
      height: prevLineHeight + 2,
    };
    return [upperRect, lowerRect];
  }

  return [defaultRect];
}

interface CompiledPdfPageProps {
  pdfDoc: pdfjsLib.PDFDocumentProxy;
  pageNumber: number;
  targetWidthPx: number;
  viewportEl: HTMLDivElement | null;
  citations: PdfCitationHotspot[];
  internalLinks: PdfInternalLink[];
  bibAnchors: PdfBibEntryAnchor[];
  bibByKey: Map<string, BibEntry>;
  doc: SyncedDocument;
  activeSelection: ActiveCitationSelection | null;
  revisionHighlights: RevisionHighlightRecord[];
  activeHighlightId: string | null;
  interactionMode: "select" | "area";
  forceRender: boolean;
  onSelectCitation: (instanceId: string, evidenceIds: string[]) => void;
  onNavigatePage: (page: number, topRatio?: number | null) => void;
  onTextSelectionDraft: (draft: PendingHighlightDraft | null) => void;
  onAreaDragComplete: (draft: PendingHighlightDraft) => void;
  onSelectHighlight: (highlightId: string) => void;
  registerPageNode: (pageNumber: number, node: HTMLDivElement | null) => void;
}

const CompiledPdfPage: React.FC<CompiledPdfPageProps> = ({
  pdfDoc,
  pageNumber,
  targetWidthPx,
  viewportEl,
  citations,
  internalLinks,
  bibAnchors,
  bibByKey,
  doc,
  activeSelection,
  revisionHighlights,
  activeHighlightId,
  interactionMode,
  forceRender,
  onSelectCitation,
  onNavigatePage,
  onTextSelectionDraft,
  onAreaDragComplete,
  onSelectHighlight,
  registerPageNode,
}) => {
  const wrapperRef = useRef<HTMLDivElement | null>(null);
  const stageRef = useRef<HTMLDivElement | null>(null);
  const canvasRef = useRef<HTMLCanvasElement | null>(null);
  const textLayerRef = useRef<HTMLDivElement | null>(null);
  const textBoxesRef = useRef<TextBox[]>([]);
  const dragOriginRef = useRef<{ x: number; y: number } | null>(null);
  const [dragBox, setDragBox] = useState<HighlightRect | null>(null);
  const [shouldRender, setShouldRender] = useState<boolean>(pageNumber <= 3 || forceRender);
  const [renderedSize, setRenderedSize] = useState<{ width: number; height: number } | null>(null);
  const [expandedCiteRects, setExpandedCiteRects] = useState<Record<string, ExpandedRect[]>>({});
  const [hoveredCiteId, setHoveredCiteId] = useState<string | null>(null);

  const setRefs = useCallback(
    (node: HTMLDivElement | null) => {
      wrapperRef.current = node;
      registerPageNode(pageNumber, node);
    },
    [pageNumber, registerPageNode]
  );

  useEffect(() => {
    if (forceRender) {
      setShouldRender(true);
    }
  }, [forceRender]);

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
      { root: viewportEl, rootMargin: "500px 0px" }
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

        renderTask = page.render({
          canvasContext: ctx,
          viewport,
          transform: dpr !== 1 ? [dpr, 0, 0, dpr, 0, 0] : undefined,
        });
        await renderTask.promise;
        if (cancelled) return;

        const textContent = await page.getTextContent();
        if (cancelled) return;

        textLayer.innerHTML = "";
        const boxes: TextBox[] = [];
        for (const rawItem of textContent.items) {
          if (!("str" in rawItem) || !rawItem.str) continue;
          const tx = pdfjsLib.Util.transform(viewport.transform, rawItem.transform);
          const fontHeight = Math.hypot(tx[2], tx[3]) || rawItem.height * viewport.scale || 10;
          const widthPx = Math.max(2, rawItem.width * viewport.scale);
          const leftPx = tx[4];
          const topPx = tx[5] - fontHeight * 0.85;

          boxes.push({
            str: rawItem.str,
            left: leftPx,
            top: topPx,
            width: widthPx,
            height: fontHeight * 1.12,
          });

          const span = document.createElement("span");
          span.textContent = rawItem.str;
          span.className = "compiled-pdf-text-span";
          span.style.left = `${leftPx}px`;
          span.style.top = `${topPx}px`;
          span.style.fontSize = `${fontHeight}px`;
          span.style.width = `${widthPx}px`;
          span.style.height = `${fontHeight * 1.15}px`;
          textLayer.appendChild(span);
        }

        const nextRects: Record<string, ExpandedRect[]> = {};
        for (const cite of citations) {
          const surname = getPrimarySurname(bibByKey.get(cite.citekey));
          nextRects[cite.instanceId] = expandCitationRectsFromTextBoxes(
            cite,
            viewport.width,
            viewport.height,
            boxes,
            surname
          );
        }

        if (!cancelled) {
          textBoxesRef.current = boxes;
          setExpandedCiteRects(nextRects);
          setRenderedSize({ width: viewport.width, height: viewport.height });
        }
      } catch (err) {
        if ((err as { name?: string })?.name === "RenderingCancelledException") {
          return;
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
          // Ignore already completed render tasks
        }
      }
    };
  }, [pdfDoc, pageNumber, targetWidthPx, shouldRender, citations, bibByKey]);

  const fallbackHeight = Math.round(targetWidthPx * (297 / 210));
  const stageWidth = renderedSize?.width ?? targetWidthPx;
  const stageHeight = renderedSize?.height ?? fallbackHeight;

  const handleStageMouseUp = useCallback(() => {
    if (interactionMode !== "select") return;
    const textLayer = textLayerRef.current;
    const stage = stageRef.current;
    if (!textLayer || !stage) return;
    const draft = buildPendingDraftFromSelection(doc, pageNumber, textLayer, stage);
    onTextSelectionDraft(draft);
  }, [interactionMode, doc, pageNumber, onTextSelectionDraft]);

  const getNormalizedPoint = (e: React.PointerEvent<HTMLDivElement>): { x: number; y: number } | null => {
    const stage = stageRef.current;
    if (!stage) return null;
    const r = stage.getBoundingClientRect();
    if (r.width <= 0 || r.height <= 0) return null;
    return {
      x: Math.max(0, Math.min(1, (e.clientX - r.left) / r.width)),
      y: Math.max(0, Math.min(1, (e.clientY - r.top) / r.height)),
    };
  };

  const handleDragPointerDown = (e: React.PointerEvent<HTMLDivElement>) => {
    if (interactionMode !== "area" || e.button !== 0) return;
    const pt = getNormalizedPoint(e);
    if (!pt) return;
    e.currentTarget.setPointerCapture(e.pointerId);
    dragOriginRef.current = pt;
    setDragBox({ left: pt.x, top: pt.y, width: 0, height: 0 });
  };

  const handleDragPointerMove = (e: React.PointerEvent<HTMLDivElement>) => {
    if (interactionMode !== "area" || !dragOriginRef.current) return;
    const pt = getNormalizedPoint(e);
    if (!pt) return;
    const origin = dragOriginRef.current;
    setDragBox({
      left: Math.min(origin.x, pt.x),
      top: Math.min(origin.y, pt.y),
      width: Math.abs(pt.x - origin.x),
      height: Math.abs(pt.y - origin.y),
    });
  };

  const handleDragPointerUp = (e: React.PointerEvent<HTMLDivElement>) => {
    if (interactionMode !== "area" || !dragOriginRef.current) return;
    const origin = dragOriginRef.current;
    dragOriginRef.current = null;
    const pt = getNormalizedPoint(e);
    if (e.currentTarget.hasPointerCapture(e.pointerId)) {
      e.currentTarget.releasePointerCapture(e.pointerId);
    }
    setDragBox(null);
    if (!pt) return;

    const area: HighlightRect = {
      left: Math.min(origin.x, pt.x),
      top: Math.min(origin.y, pt.y),
      width: Math.abs(pt.x - origin.x),
      height: Math.abs(pt.y - origin.y),
    };
    if (area.width < 0.012 || area.height < 0.01) return;

    const quotedText = extractTextInArea(textBoxesRef.current, stageWidth, stageHeight, area);
    const sec = resolveSectionForPage(doc, pageNumber);
    onAreaDragComplete({
      page: pageNumber,
      mode: "area",
      rects: [area],
      quotedText,
      sectionId: sec.sectionId,
      sectionLabel: sec.sectionLabel,
    });
  };

  return (
    <div
      ref={setRefs}
      data-pdf-page={pageNumber}
      className="compiled-pdf-sheet"
      aria-label={`Halaman ${pageNumber} dari naskah PDF LaTeX`}
    >
      <div
        ref={stageRef}
        className={`compiled-pdf-stage${interactionMode === "area" ? " is-area-mode" : ""}`}
        style={{
          width: `${stageWidth}px`,
          height: `${stageHeight}px`,
        }}
        onMouseUp={handleStageMouseUp}
        onKeyUp={handleStageMouseUp}
      >
        <canvas ref={canvasRef} className="compiled-pdf-canvas" />
        <div ref={textLayerRef} className="compiled-pdf-text-layer" />

        {renderedSize && revisionHighlights.length > 0 && (
          <div className="compiled-pdf-revision-layer">
            {revisionHighlights.map((hl) => {
              const isActive = activeHighlightId === hl.id;
              const isResolved = hl.status === "resolved";
              const label = `${getStatusLabel(hl.status)} - ${getCategoryShortLabel(hl.category)}: ${hl.comment}`;
              return (
                <React.Fragment key={hl.id}>
                  {hl.rects.map((rect, rIdx) => (
                    <button
                      key={`${hl.id}-r-${rIdx}`}
                      type="button"
                      className={`compiled-pdf-revision-rect color-${hl.color}${isResolved ? " is-resolved" : ""}${isActive ? " is-active" : ""}`}
                      style={{
                        left: `${rect.left * 100}%`,
                        top: `${rect.top * 100}%`,
                        width: `${rect.width * 100}%`,
                        height: `${rect.height * 100}%`,
                      }}
                      tabIndex={rIdx === 0 ? 0 : -1}
                      aria-hidden={rIdx > 0 ? true : undefined}
                      aria-label={rIdx === 0 ? `Sorotan revisi halaman ${pageNumber}: ${label}` : undefined}
                      title={label}
                      onClick={(e) => {
                        e.stopPropagation();
                        onSelectHighlight(hl.id);
                      }}
                    />
                  ))}
                </React.Fragment>
              );
            })}
          </div>
        )}

        {renderedSize && (
          <div className="compiled-pdf-annot-layer">
            {internalLinks.map((lnk, idx) => (
              <button
                key={`lnk-${pageNumber}-${idx}`}
                type="button"
                className="compiled-pdf-internal-link"
                style={{
                  left: `${lnk.left * 100}%`,
                  top: `${lnk.top * 100}%`,
                  width: `${lnk.width * 100}%`,
                  height: `${lnk.height * 100}%`,
                }}
                onClick={() => onNavigatePage(lnk.targetPage, lnk.targetTopRatio)}
                aria-label={`Lompat ke halaman PDF ${lnk.targetPage}`}
                title={`Lompat ke halaman ${lnk.targetPage}`}
              />
            ))}

            {citations.map((cite) => {
              const isActive = activeSelection?.instanceId === cite.instanceId;
              const isHovered = hoveredCiteId === cite.instanceId;
              const rects = expandedCiteRects[cite.instanceId];
              const labelInfo = doc.citationLabels?.[cite.citekey]?.parenthetical || cite.citekey;
              const ev = doc.evidences[cite.evidenceIds[0]];
              const ariaLabel = ev
                ? `Buka bukti sitasi ${labelInfo}, halaman ${ev.page} PDF sumber`
                : `Buka bukti sitasi ${labelInfo}`;
              const titleText = `Klik untuk membuka bukti PDF: ${labelInfo}${ev ? ` (hal. ${ev.page})` : ""}`;

              if (!rects || rects.length === 0) {
                return (
                  <button
                    key={cite.instanceId}
                    type="button"
                    className={`compiled-pdf-cite-hotspot${isActive ? " is-active" : ""}${isHovered ? " is-hovered" : ""}`}
                    style={{
                      left: `${cite.left * 100}%`,
                      top: `${cite.top * 100}%`,
                      width: `${cite.width * 100}%`,
                      height: `${cite.height * 100}%`,
                    }}
                    aria-pressed={isActive}
                    aria-label={ariaLabel}
                    title={titleText}
                    onMouseEnter={() => setHoveredCiteId(cite.instanceId)}
                    onMouseLeave={() => setHoveredCiteId((cur) => (cur === cite.instanceId ? null : cur))}
                    onClick={() => onSelectCitation(cite.instanceId, cite.evidenceIds)}
                  />
                );
              }

              return (
                <React.Fragment key={cite.instanceId}>
                  {rects.map((rect, fragIdx) => (
                    <button
                      key={`${cite.instanceId}-frag-${fragIdx}`}
                      type="button"
                      className={`compiled-pdf-cite-hotspot${isActive ? " is-active" : ""}${isHovered ? " is-hovered" : ""}`}
                      style={{
                        left: `${rect.left}px`,
                        top: `${rect.top}px`,
                        width: `${rect.width}px`,
                        height: `${rect.height}px`,
                      }}
                      tabIndex={fragIdx === 0 ? 0 : -1}
                      aria-hidden={fragIdx > 0 ? true : undefined}
                      aria-pressed={fragIdx === 0 ? isActive : undefined}
                      aria-label={fragIdx === 0 ? ariaLabel : undefined}
                      title={titleText}
                      onMouseEnter={() => setHoveredCiteId(cite.instanceId)}
                      onMouseLeave={() => setHoveredCiteId((cur) => (cur === cite.instanceId ? null : cur))}
                      onClick={() => onSelectCitation(cite.instanceId, cite.evidenceIds)}
                    />
                  ))}
                </React.Fragment>
              );
            })}

            {bibAnchors.map((anchor) => {
              const instanceId = `pdf-bib-${anchor.citekey}`;
              const isActive = activeSelection?.instanceId === instanceId;
              const labelInfo = doc.citationLabels?.[anchor.citekey]?.parenthetical || anchor.citekey;
              return (
                <button
                  key={instanceId}
                  type="button"
                  className={`compiled-pdf-bib-btn${isActive ? " is-active" : ""}`}
                  style={{
                    top: `${anchor.topRatio * 100}%`,
                  }}
                  aria-pressed={isActive}
                  aria-label={`Buka PDF bukti untuk referensi ${labelInfo}`}
                  title={`Buka PDF sumber (${anchor.evidenceIds.length} kutipan)`}
                  onClick={() => onSelectCitation(instanceId, anchor.evidenceIds)}
                >
                  PDF ({anchor.evidenceIds.length})
                </button>
              );
            })}
          </div>
        )}

        {renderedSize && interactionMode === "area" && (
          <div
            className="compiled-pdf-drag-layer"
            aria-label={`Area tarik kotak highlight halaman ${pageNumber}`}
            onPointerDown={handleDragPointerDown}
            onPointerMove={handleDragPointerMove}
            onPointerUp={handleDragPointerUp}
            onPointerCancel={() => {
              dragOriginRef.current = null;
              setDragBox(null);
            }}
          >
            {dragBox && (
              <div
                className="compiled-pdf-drag-preview"
                style={{
                  left: `${dragBox.left * 100}%`,
                  top: `${dragBox.top * 100}%`,
                  width: `${dragBox.width * 100}%`,
                  height: `${dragBox.height * 100}%`,
                }}
              />
            )}
          </div>
        )}
      </div>
    </div>
  );
};

export const CompiledPdfViewer: React.FC<CompiledPdfViewerProps> = ({
  doc,
  activeSnapshot,
  snapshots,
  revisionHighlights,
  activeHighlightId,
  revisionMode,
  compareLiveOpen,
  activeSelection,
  jumpRequest,
  onSelectCitation,
  onFallbackHtml,
  onSwitchSnapshot,
  onPinSnapshot,
  onToggleCompareLive,
  onOpenComposer,
  onSelectHighlight,
}) => {
  const canEditRevisions = revisionMode === "readwrite";
  const [viewportEl, setViewportEl] = useState<HTMLDivElement | null>(null);
  const pageNodesRef = useRef<Map<number, HTMLDivElement>>(new Map());
  const [pdfDoc, setPdfDoc] = useState<pdfjsLib.PDFDocumentProxy | null>(null);
  const [numPages, setNumPages] = useState<number>(doc.pdfOverlay?.totalPages ?? 0);
  const [currentPage, setCurrentPage] = useState<number>(1);
  const [zoom, setZoom] = useState<number>(1);
  const [viewportWidth, setViewportWidth] = useState<number>(794);
  const [loading, setLoading] = useState<boolean>(true);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);
  const [forcedPage, setForcedPage] = useState<number | null>(null);
  const [interactionMode, setInteractionMode] = useState<"select" | "area">("select");
  const [pendingSelectionDraft, setPendingSelectionDraft] = useState<PendingHighlightDraft | null>(null);
  const [snapshotMenuOpen, setSnapshotMenuOpen] = useState<boolean>(false);
  const snapshotMenuRef = useRef<HTMLDivElement | null>(null);
  const snapshotTriggerRef = useRef<HTMLButtonElement | null>(null);

  const rawCompiledPdfUrl = activeSnapshot ? activeSnapshot.pdfUrl : doc.meta.compiledPdfUrl;
  const compiledPdfUrl = rawCompiledPdfUrl
    ? activeSnapshot
      ? withBaseUrl(rawCompiledPdfUrl)
      : withBaseUrl(
          `${rawCompiledPdfUrl}?v=${encodeURIComponent(
            `${doc.sourceHash}-${doc.pdfOverlay?.totalPages ?? 0}-${doc.pdfOverlay?.citations.length ?? 0}`
          )}`
        )
    : null;

  const bibByKey = useMemo(() => {
    const map = new Map<string, BibEntry>();
    for (const entry of doc.bibliography) {
      map.set(entry.key, entry);
    }
    return map;
  }, [doc.bibliography]);

  const citationsByPage = useMemo(() => {
    const map = new Map<number, PdfCitationHotspot[]>();
    for (const c of doc.pdfOverlay?.citations ?? []) {
      const list = map.get(c.page) ?? [];
      list.push(c);
      map.set(c.page, list);
    }
    return map;
  }, [doc.pdfOverlay]);

  const linksByPage = useMemo(() => {
    const map = new Map<number, PdfInternalLink[]>();
    for (const l of doc.pdfOverlay?.internalLinks ?? []) {
      const list = map.get(l.page) ?? [];
      list.push(l);
      map.set(l.page, list);
    }
    return map;
  }, [doc.pdfOverlay]);

  const bibAnchorsByPage = useMemo(() => {
    const map = new Map<number, PdfBibEntryAnchor[]>();
    for (const b of doc.pdfOverlay?.bibAnchors ?? []) {
      const list = map.get(b.page) ?? [];
      list.push(b);
      map.set(b.page, list);
    }
    return map;
  }, [doc.pdfOverlay]);

  const revisionHighlightsByPage = useMemo(() => {
    const map = new Map<number, RevisionHighlightRecord[]>();
    for (const hl of revisionHighlights) {
      const list = map.get(hl.page) ?? [];
      list.push(hl);
      map.set(hl.page, list);
    }
    return map;
  }, [revisionHighlights]);

  useEffect(() => {
    setPendingSelectionDraft(null);
  }, [doc.sourceHash, activeSnapshot?.id, interactionMode]);

  const registerPageNode = useCallback((pageNumber: number, node: HTMLDivElement | null) => {
    if (node) {
      pageNodesRef.current.set(pageNumber, node);
    } else {
      pageNodesRef.current.delete(pageNumber);
    }
  }, []);

  useEffect(() => {
    if (!viewportEl) return;
    const updateWidth = () => {
      const w = viewportEl.clientWidth;
      if (w > 0) setViewportWidth(w);
    };
    updateWidth();
    if (typeof ResizeObserver === "undefined") return;
    const ro = new ResizeObserver(updateWidth);
    ro.observe(viewportEl);
    return () => ro.disconnect();
  }, [viewportEl]);

  useEffect(() => {
    if (!compiledPdfUrl) {
      setLoading(false);
      setErrorMsg("PDF hasil kompilasi LaTeX belum tersedia.");
      return;
    }

    let cancelled = false;
    setLoading(true);
    setErrorMsg(null);
    setPdfDoc(null);

    const loadingTask = pdfjsLib.getDocument({
      url: compiledPdfUrl,
      withCredentials: compiledPdfUrl.includes("/api/"),
    });
    loadingTask.promise
      .then((loaded) => {
        if (cancelled) {
          loaded.destroy();
          return;
        }
        setPdfDoc(loaded);
        setNumPages(loaded.numPages);
        setLoading(false);
      })
      .catch(() => {
        if (!cancelled) {
          setErrorMsg("Gagal memuat PDF hasil kompilasi LaTeX.");
          setLoading(false);
        }
      });

    return () => {
      cancelled = true;
      loadingTask.destroy().catch(() => {
        // Ignore cleanup errors
      });
    };
  }, [compiledPdfUrl]);

  useEffect(() => {
    if (!pdfDoc || !viewportEl || numPages === 0) return;
    const observer = new IntersectionObserver(
      (entries) => {
        let bestPage: number | null = null;
        let bestRatio = 0;
        for (const entry of entries) {
          if (entry.isIntersecting && entry.intersectionRatio > bestRatio) {
            const p = Number((entry.target as HTMLElement).dataset.pdfPage);
            if (!Number.isNaN(p)) {
              bestRatio = entry.intersectionRatio;
              bestPage = p;
            }
          }
        }
        if (bestPage !== null) {
          setCurrentPage(bestPage);
        }
      },
      { root: viewportEl, threshold: [0.15, 0.4, 0.7] }
    );

    for (const node of pageNodesRef.current.values()) {
      observer.observe(node);
    }
    return () => observer.disconnect();
  }, [pdfDoc, viewportEl, numPages]);

  const scrollToPdfPage = useCallback(
    (targetPage: number, topRatio?: number | null) => {
      const clamped = Math.max(1, Math.min(numPages || targetPage, targetPage));
      setForcedPage(clamped);
      setCurrentPage(clamped);
      requestAnimationFrame(() => {
        const node = pageNodesRef.current.get(clamped);
        if (!node || !viewportEl) return;
        const prefersReduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
        const vpRect = viewportEl.getBoundingClientRect();
        const nodeRect = node.getBoundingClientRect();
        const offsetY = topRatio ? nodeRect.height * Math.max(0, topRatio - 0.05) : 0;
        const destTop = Math.max(0, viewportEl.scrollTop + (nodeRect.top - vpRect.top) + offsetY - 12);
        viewportEl.scrollTo({
          top: destTop,
          behavior: prefersReduced ? "auto" : "smooth",
        });
      });
    },
    [numPages, viewportEl]
  );

  useEffect(() => {
    if (!jumpRequest || !pdfDoc) return;
    scrollToPdfPage(jumpRequest.page, jumpRequest.topRatio);
  }, [jumpRequest, pdfDoc, scrollToPdfPage]);

  const baseTargetWidth = Math.min(794, Math.max(280, viewportWidth - 36));
  const pageWidthPx = Math.round(baseTargetWidth * zoom);
  const totalInteractiveCites = doc.pdfOverlay?.citations.length ?? 0;
  const pageNumbers = useMemo(
    () => Array.from({ length: numPages }, (_, idx) => idx + 1),
    [numPages]
  );

  const handleOpenPendingDraft = useCallback(() => {
    if (!pendingSelectionDraft) return;
    onOpenComposer(pendingSelectionDraft);
    setPendingSelectionDraft(null);
    window.getSelection()?.removeAllRanges();
  }, [pendingSelectionDraft, onOpenComposer]);

  useEffect(() => {
    if (!snapshotMenuOpen) return;
    const onPointerDown = (e: MouseEvent) => {
      if (snapshotMenuRef.current && !snapshotMenuRef.current.contains(e.target as Node)) {
        setSnapshotMenuOpen(false);
      }
    };
    const onKeyDown = (e: KeyboardEvent) => {
      if (e.key === "Escape") {
        e.stopPropagation();
        setSnapshotMenuOpen(false);
        snapshotTriggerRef.current?.focus();
      }
    };
    document.addEventListener("mousedown", onPointerDown);
    window.addEventListener("keydown", onKeyDown, true);
    return () => {
      document.removeEventListener("mousedown", onPointerDown);
      window.removeEventListener("keydown", onKeyDown, true);
    };
  }, [snapshotMenuOpen]);

  return (
    <div className="compiled-pdf-shell">
      <div className="pdf-controls-bar compiled-pdf-controls" role="region" aria-label="Kontrol tampilan PDF LaTeX">
        <div className="pdf-controls-group">
          <button
            type="button"
            className="pdf-ctrl-btn"
            disabled={currentPage <= 1 || numPages === 0}
            onClick={() => scrollToPdfPage(currentPage - 1)}
          >
            Sebelumnya
          </button>
          <span className="pdf-page-indicator">
            Hal. {currentPage} / {numPages || "?"}
          </span>
          <button
            type="button"
            className="pdf-ctrl-btn"
            disabled={numPages === 0 || currentPage >= numPages}
            onClick={() => scrollToPdfPage(currentPage + 1)}
          >
            Berikutnya
          </button>
          {totalInteractiveCites > 0 && (
            <span className="compiled-pdf-cite-hint">
              {totalInteractiveCites} sitasi
            </span>
          )}
        </div>

        <div className="pdf-controls-group">
          {revisionMode !== "auth_required" && (
            <div ref={snapshotMenuRef} className="snapshot-menu-anchor">
            <button
              ref={snapshotTriggerRef}
              type="button"
              className={`pdf-ctrl-btn snapshot-trigger-btn${activeSnapshot ? " is-snapshot" : ""}`}
              aria-expanded={snapshotMenuOpen}
              aria-haspopup="dialog"
              onClick={() => setSnapshotMenuOpen((v) => !v)}
              title={
                activeSnapshot
                  ? `Snapshot Beku: ${activeSnapshot.label || activeSnapshot.id} (${activeSnapshot.sessionDate})`
                  : `Build Aktif (#${doc.sourceHash.slice(0, 8)})`
              }
            >
              <span className="snapshot-trigger-text">
                {activeSnapshot
                  ? `${activeSnapshot.versionTag ? `${activeSnapshot.versionTag}: ` : "Snapshot: "}${activeSnapshot.label || activeSnapshot.id}`
                  : `Live (#${doc.sourceHash.slice(0, 8)})`}
              </span>
              <span aria-hidden="true">▾</span>
            </button>

            {snapshotMenuOpen && (
              <div
                className="snapshot-popover"
                role="dialog"
                aria-label="Pengaturan Versi Build dan Snapshot"
              >
                <div className="snapshot-popover-head">
                  <span className={`snapshot-banner-tag${activeSnapshot ? " is-snapshot" : ""}`}>
                    {activeSnapshot
                      ? `SNAPSHOT ${activeSnapshot.versionTag || "BEKU"}`
                      : "LIVE BUILD"}
                  </span>
                  <div className="snapshot-popover-sub">
                    {activeSnapshot ? (
                      <>
                        <strong>{activeSnapshot.label || activeSnapshot.id}</strong>
                        {activeSnapshot.changelog && <div>{activeSnapshot.changelog}</div>}
                        <div>
                          {activeSnapshot.sessionDate} | #{activeSnapshot.sourceHash.slice(0, 8)}
                          {activeSnapshot.gitCommit ? ` | ${activeSnapshot.gitCommit}` : ""}
                        </div>
                      </>
                    ) : (
                      <>
                        <strong>Build Aktif (#{doc.sourceHash.slice(0, 8)})</strong>
                        {revisionMode === "readonly" && (
                          <div>Mode Baca (Statis) - sorotan revisi tersimpan tetap tampil</div>
                        )}
                        {revisionMode === "offline" && (
                          <div>Server revisi lokal nonaktif (mode baca)</div>
                        )}
                      </>
                    )}
                  </div>
                </div>

                {snapshots.length > 0 && (
                  <div className="revision-field">
                    <label htmlFor="snapshot-switcher-select" className="revision-field-label">
                      Pilih Versi Naskah
                    </label>
                    <select
                      id="snapshot-switcher-select"
                      className="revision-select"
                      value={activeSnapshot?.id ?? ""}
                      onChange={(e) => {
                        onSwitchSnapshot(e.target.value || null);
                        setSnapshotMenuOpen(false);
                      }}
                    >
                      <option value="">Build Aktif (Live)</option>
                      {snapshots.map((s) => (
                        <option key={s.id} value={s.id}>
                          {s.versionTag ? `${s.versionTag} - ` : ""}{s.label || s.id} ({s.sessionDate})
                        </option>
                      ))}
                    </select>
                  </div>
                )}

                <div className="snapshot-popover-actions">
                  {activeSnapshot ? (
                    <>
                      <button
                        type="button"
                        className="pdf-ctrl-btn"
                        onClick={() => {
                          onSwitchSnapshot(null);
                          setSnapshotMenuOpen(false);
                        }}
                      >
                        Kembali ke Live Build
                      </button>
                      <button
                        type="button"
                        className={`pdf-ctrl-btn${compareLiveOpen ? " is-active" : ""}`}
                        aria-pressed={compareLiveOpen}
                        onClick={() => {
                          onToggleCompareLive();
                          setSnapshotMenuOpen(false);
                        }}
                      >
                        {compareLiveOpen ? "Tutup Bandingkan Live" : "Bandingkan Live"}
                      </button>
                    </>
                  ) : (
                    canEditRevisions && (
                      <button
                        type="button"
                        className="revision-primary-btn"
                        style={{ minHeight: "38px", width: "100%" }}
                        onClick={() => {
                          onPinSnapshot();
                          setSnapshotMenuOpen(false);
                        }}
                      >
                        Pin Snapshot Build Ini
                      </button>
                    )
                  )}
                </div>
              </div>
            )}
          </div>
          )}

          {canEditRevisions && (
            <div className="pdf-tool-toggle" role="group" aria-label="Alat highlight masukan dospem">
              <button
                type="button"
                className={`pdf-tool-btn${interactionMode === "select" ? " is-active" : ""}`}
                aria-pressed={interactionMode === "select"}
                onClick={() => setInteractionMode("select")}
              >
                Pilih Teks
              </button>
              <button
                type="button"
                className={`pdf-tool-btn${interactionMode === "area" ? " is-active" : ""}`}
                aria-pressed={interactionMode === "area"}
                onClick={() => setInteractionMode("area")}
              >
                Kotak Area
              </button>
            </div>
          )}
          <button
            type="button"
            className="pdf-ctrl-btn"
            onClick={() => setZoom((z) => Math.max(0.7, Number((z - 0.15).toFixed(2))))}
            disabled={zoom <= 0.7}
            aria-label="Perkecil tampilan PDF"
          >
            -
          </button>
          <button
            type="button"
            className="pdf-ctrl-btn"
            onClick={() => setZoom(1)}
            aria-label="Atur ulang zoom ke pas lebar"
            title="Pas lebar panel"
          >
            {Math.round(zoom * 100)}%
          </button>
          <button
            type="button"
            className="pdf-ctrl-btn"
            onClick={() => setZoom((z) => Math.min(1.6, Number((z + 0.15).toFixed(2))))}
            disabled={zoom >= 1.6}
            aria-label="Perbesar tampilan PDF"
          >
            +
          </button>
        </div>
      </div>

      {pendingSelectionDraft && canEditRevisions && (
        <div
          className="pdf-selection-action-bar"
          style={{
            left: `${pendingSelectionDraft.anchorClientX ?? 24}px`,
            top: `${pendingSelectionDraft.anchorClientY ?? 88}px`,
          }}
          role="region"
          aria-label="Aksi teks terpilih"
        >
          <button
            type="button"
            className="revision-primary-btn"
            style={{ minHeight: "36px", padding: "0 12px", fontSize: "0.82rem" }}
            onClick={handleOpenPendingDraft}
          >
            Catat Highlight
          </button>
          <button
            type="button"
            className="pdf-ctrl-btn"
            onClick={() => {
              setPendingSelectionDraft(null);
              window.getSelection()?.removeAllRanges();
            }}
          >
            Batal
          </button>
        </div>
      )}

      <div ref={setViewportEl} className="compiled-pdf-viewport">
        {loading && (
          <div className="state-card" role="status">
            <p className="state-title">Memuat PDF hasil kompilasi LaTeX</p>
            <p className="state-desc">
              Merender halaman A4 asli dari hasil kompilasi XeLaTeX beserta lapisan sitasi interaktif.
            </p>
          </div>
        )}

        {errorMsg && !loading && (
          <div className="state-card" role="alert">
            <p className="state-title">PDF LaTeX tidak dapat ditampilkan</p>
            <p className="state-desc">{errorMsg}</p>
            <button type="button" className="toolbar-btn" onClick={onFallbackHtml}>
              Buka Mode Teks HTML
            </button>
          </div>
        )}

        {!loading && !errorMsg && pdfDoc && (
          <div className="compiled-pdf-stack">
            {pageNumbers.map((pageNumber) => (
              <CompiledPdfPage
                key={`${compiledPdfUrl}-${pageNumber}`}
                pdfDoc={pdfDoc}
                pageNumber={pageNumber}
                targetWidthPx={pageWidthPx}
                viewportEl={viewportEl}
                citations={citationsByPage.get(pageNumber) ?? []}
                internalLinks={linksByPage.get(pageNumber) ?? []}
                bibAnchors={bibAnchorsByPage.get(pageNumber) ?? []}
                bibByKey={bibByKey}
                doc={doc}
                activeSelection={activeSelection}
                revisionHighlights={revisionHighlightsByPage.get(pageNumber) ?? []}
                activeHighlightId={activeHighlightId}
                interactionMode={canEditRevisions ? interactionMode : "select"}
                forceRender={forcedPage === pageNumber}
                onSelectCitation={onSelectCitation}
                onNavigatePage={scrollToPdfPage}
                onTextSelectionDraft={setPendingSelectionDraft}
                onAreaDragComplete={(draft) => {
                  if (canEditRevisions) onOpenComposer(draft);
                }}
                onSelectHighlight={onSelectHighlight}
                registerPageNode={registerPageNode}
              />
            ))}
          </div>
        )}
      </div>
    </div>
  );
};
