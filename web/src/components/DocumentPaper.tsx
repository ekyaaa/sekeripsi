import React, { useEffect, useLayoutEffect, useMemo, useRef, useState } from "react";
import type {
  ActiveCitationSelection,
  BibEntry,
  DocBlock,
  SyncedDocument,
} from "../types";
import { InlineRenderer } from "./InlineRenderer";

interface DocumentPaperProps {
  doc: SyncedDocument;
  activeSelection: ActiveCitationSelection | null;
  onSelectCitation: (instanceId: string, evidenceIds: string[]) => void;
}

// Physical A4 at 96 DPI (210mm x 297mm) with Polinema margins (L 4cm, R/T/B 3cm)
const A4_WIDTH_PX = 794;
const A4_HEIGHT_PX = 1123;
const A4_MAX_BODY_HEIGHT = 868;
const MOBILE_BREAKPOINT_PX = 560;

type FlowItem =
  | {
      kind: "block";
      key: string;
      block: DocBlock;
      startsNewPage: boolean;
      numberingMode?: "roman" | "arabic";
      isSubheading: boolean;
    }
  | {
      kind: "bib_heading";
      key: string;
      startsNewPage: boolean;
      numberingMode: "arabic";
      isSubheading: boolean;
    }
  | {
      kind: "bib_item";
      key: string;
      entry: BibEntry;
      startsNewPage: boolean;
      isSubheading: boolean;
    };

interface PaginatedSheet {
  pageNumberLabel: string;
  items: FlowItem[];
}

function toRoman(num: number): string {
  const romans: Array<[number, string]> = [
    [10, "x"],
    [9, "ix"],
    [5, "v"],
    [4, "iv"],
    [1, "i"],
  ];
  let n = num;
  let out = "";
  for (const [val, sym] of romans) {
    while (n >= val) {
      out += sym;
      n -= val;
    }
  }
  return out || String(num);
}

export const DocumentPaper: React.FC<DocumentPaperProps> = ({
  doc,
  activeSelection,
  onSelectCitation,
}) => {
  const hostRef = useRef<HTMLDivElement | null>(null);
  const measureRef = useRef<HTMLDivElement | null>(null);
  const [containerWidth, setContainerWidth] = useState<number>(A4_WIDTH_PX + 40);
  const [itemHeights, setItemHeights] = useState<number[] | null>(null);

  const activeEvId =
    activeSelection && activeSelection.evidenceIds[activeSelection.activeIndex];
  const activeCiteKey = activeEvId ? doc.evidences[activeEvId]?.citekey : null;
  const isProposal1 = doc.meta.layoutPreset === "polinema-proposal-1";
  const maxBodyHeight = isProposal1 ? 878 : A4_MAX_BODY_HEIGHT;

  const flowItems = useMemo<FlowItem[]>(() => {
    const items: FlowItem[] = [];
    let seenNumberedChapter = false;

    doc.blocks.forEach((block, idx) => {
      const isChapter = block.type === "heading" && block.level === 1;
      let numberingMode: "roman" | "arabic" | undefined;
      if (isChapter) {
        if (block.unnumbered && !seenNumberedChapter) {
          numberingMode = "roman";
        } else {
          seenNumberedChapter = true;
          numberingMode = "arabic";
        }
      }
      items.push({
        kind: "block",
        key: `b-${idx}`,
        block,
        startsNewPage: isChapter,
        numberingMode,
        isSubheading: block.type === "heading" && block.level >= 2,
      });
    });

    items.push({
      kind: "bib_heading",
      key: "bib-heading",
      startsNewPage: true,
      numberingMode: "arabic",
      isSubheading: false,
    });

    doc.bibliography.forEach((entry) => {
      items.push({
        kind: "bib_item",
        key: `bib-item-${entry.key}`,
        entry,
        startsNewPage: false,
        isSubheading: false,
      });
    });

    return items;
  }, [doc]);

  useEffect(() => {
    const el = hostRef.current;
    if (!el) return;
    const updateWidth = () => setContainerWidth(el.clientWidth);
    updateWidth();
    const ro = new ResizeObserver(updateWidth);
    ro.observe(el);
    return () => ro.disconnect();
  }, []);

  const measureItems = () => {
    const container = measureRef.current;
    if (!container) return;
    const children = Array.from(container.children) as HTMLElement[];
    if (children.length !== flowItems.length) return;
    const heights = children.map((child) => {
      const rect = child.getBoundingClientRect();
      const cs = window.getComputedStyle(child);
      const mt = parseFloat(cs.marginTop) || 0;
      const mb = parseFloat(cs.marginBottom) || 0;
      return Math.ceil(rect.height + mt + mb);
    });
    setItemHeights(heights);
  };

  useLayoutEffect(() => {
    measureItems();
    let active = true;
    if (document.fonts && document.fonts.ready) {
      document.fonts.ready.then(() => {
        if (active) measureItems();
      });
    }
    return () => {
      active = false;
    };
  }, [flowItems]);

  const sheets = useMemo<PaginatedSheet[]>(() => {
    const heights = itemHeights;
    const result: PaginatedSheet[] = [];
    let currentItems: FlowItem[] = [];
    let currentHeight = 0;
    let currentMode: "roman" | "arabic" = "arabic";
    let romanCounter = 0;
    // In contoh proposal 1.pdf, pages 1-5 are Cover, Pengesahan, Daftar Isi, Daftar Gambar, Daftar Tabel
    let arabicCounter = isProposal1 ? 5 : 0;

    const commitPage = () => {
      if (currentItems.length === 0) return;
      let label: string;
      if (currentMode === "roman") {
        romanCounter += 1;
        label = toRoman(romanCounter);
      } else {
        arabicCounter += 1;
        label = String(arabicCounter);
      }
      result.push({ pageNumberLabel: label, items: currentItems });
      currentItems = [];
      currentHeight = 0;
    };

    flowItems.forEach((item, idx) => {
      const h = heights ? heights[idx] ?? 60 : 60;
      const nextH = heights ? heights[idx + 1] ?? 0 : 0;

      if (item.startsNewPage && currentItems.length > 0) {
        commitPage();
      }

      if (item.kind !== "bib_item" && item.numberingMode) {
        currentMode = item.numberingMode;
      }

      const wouldOverflow =
        currentItems.length > 0 && currentHeight + h > maxBodyHeight;
      const wouldOrphanSubheading =
        item.isSubheading &&
        currentItems.length > 0 &&
        currentHeight + h + Math.min(nextH, 96) > maxBodyHeight;

      if (wouldOverflow || wouldOrphanSubheading) {
        commitPage();
      }

      currentItems.push(item);
      currentHeight += h;
    });

    commitPage();
    return result;
  }, [flowItems, itemHeights, isProposal1, maxBodyHeight]);

  const renderFlowItem = (item: FlowItem, isMeasurePass = false) => {
    if (item.kind === "bib_heading") {
      return (
        <h2
          key={item.key}
          id={isMeasurePass ? undefined : "daftar-pustaka-heading"}
          className="doc-h2 doc-chapter-heading"
        >
          DAFTAR PUSTAKA
        </h2>
      );
    }

    if (item.kind === "bib_item") {
      const entry = item.entry;
      const isBibActive = !isMeasurePass && activeCiteKey === entry.key;
      const venue = entry.journal || entry.booktitle || "";
      const evIdsForKey = Object.entries(doc.evidences)
        .filter(([, ev]) => ev.citekey === entry.key)
        .map(([id]) => id);

      return (
        <div
          key={item.key}
          id={isMeasurePass ? undefined : `bib-${entry.key}`}
          className={`bib-harvard-item${isBibActive ? " is-active" : ""}`}
        >
          <div className="bib-harvard-text">
            {entry.harvardAuthors || entry.author || entry.key} (
            {entry.year || "n.d."}). {entry.title || entry.key}.
            {venue ? (
              <>
                {" "}
                <em>{venue}</em>
              </>
            ) : null}
            {entry.volume ? (
              <>
                , <em>{entry.volume}</em>
              </>
            ) : null}
            {entry.pages ? `, ${entry.pages}` : ""}.
            {isProposal1 && entry.doi ? ` https://doi.org/${entry.doi}` : ""}
          </div>
          <div className="bib-actions">
            {evIdsForKey.length > 0 && (
              <button
                type="button"
                className="bib-open-btn"
                onClick={() =>
                  onSelectCitation(`bib-${entry.key}`, evIdsForKey)
                }
              >
                Buka PDF Bukti ({evIdsForKey.length} kutipan)
              </button>
            )}
            {entry.doi && (
              <a
                href={`https://doi.org/${entry.doi}`}
                target="_blank"
                rel="noreferrer"
                className="bib-doi-link"
              >
                DOI: {entry.doi}
              </a>
            )}
          </div>
        </div>
      );
    }

    const { block, key } = item;
    switch (block.type) {
      case "heading": {
        const content = (
          <>
            {!block.unnumbered && block.number && (
              <span className="heading-num">{block.number}</span>
            )}
            <InlineRenderer
              nodes={block.children}
              keyPrefix={isMeasurePass ? `m-${key}` : key}
              citationLabels={doc.citationLabels}
              activeSelection={isMeasurePass ? null : activeSelection}
              onSelectCitation={onSelectCitation}
            />
          </>
        );
        if (block.level === 1) {
          return (
            <h2
              key={key}
              id={isMeasurePass ? undefined : block.id}
              className="doc-h2 doc-chapter-heading"
            >
              {content}
            </h2>
          );
        }
        if (block.level === 2) {
          return (
            <h3 key={key} id={isMeasurePass ? undefined : block.id} className="doc-h3">
              {content}
            </h3>
          );
        }
        return (
          <h4 key={key} id={isMeasurePass ? undefined : block.id} className="doc-h4">
            {content}
          </h4>
        );
      }

      case "paragraph":
        return (
          <p key={key} className="doc-p">
            <InlineRenderer
              nodes={block.children}
              keyPrefix={isMeasurePass ? `m-${key}` : key}
              citationLabels={doc.citationLabels}
              activeSelection={isMeasurePass ? null : activeSelection}
              onSelectCitation={onSelectCitation}
            />
          </p>
        );

      case "blockquote":
        return (
          <blockquote key={key} className="doc-blockquote">
            <InlineRenderer
              nodes={block.children}
              keyPrefix={isMeasurePass ? `m-${key}` : key}
              citationLabels={doc.citationLabels}
              activeSelection={isMeasurePass ? null : activeSelection}
              onSelectCitation={onSelectCitation}
            />
          </blockquote>
        );

      case "list": {
        const ListTag = block.ordered ? "ol" : "ul";
        return (
          <ListTag key={key} className="doc-list">
            {block.items.map((itemNodes, itemIdx) => (
              <li key={`${key}-li-${itemIdx}`}>
                <InlineRenderer
                  nodes={itemNodes}
                  keyPrefix={isMeasurePass ? `m-${key}-li-${itemIdx}` : `${key}-li-${itemIdx}`}
                  citationLabels={doc.citationLabels}
                  activeSelection={isMeasurePass ? null : activeSelection}
                  onSelectCitation={onSelectCitation}
                />
              </li>
            ))}
          </ListTag>
        );
      }

      case "figure":
        return (
          <figure
            key={key}
            id={isMeasurePass ? undefined : block.id}
            className="doc-figure-block"
          >
            <div className="doc-figure-placeholder">
              <em>{block.placeholderText || `Placeholder Gambar ${block.number}`}</em>
            </div>
            <figcaption className="doc-figure-caption">
              Gambar {block.number}{" "}
              <InlineRenderer
                nodes={block.caption}
                keyPrefix={isMeasurePass ? `m-${key}-fcap` : `${key}-fcap`}
                citationLabels={doc.citationLabels}
                activeSelection={isMeasurePass ? null : activeSelection}
                onSelectCitation={onSelectCitation}
              />
            </figcaption>
          </figure>
        );

      case "table":
        return (
          <figure
            key={key}
            id={isMeasurePass ? undefined : block.id}
            className="doc-table-figure"
          >
            <figcaption className="doc-table-caption">
              Tabel {block.number}
              {isProposal1 ? " " : ". "}
              <InlineRenderer
                nodes={block.caption}
                keyPrefix={isMeasurePass ? `m-${key}-cap` : `${key}-cap`}
                citationLabels={doc.citationLabels}
                activeSelection={isMeasurePass ? null : activeSelection}
                onSelectCitation={onSelectCitation}
              />
            </figcaption>
            <div
              className="doc-table-scroll"
              tabIndex={isMeasurePass ? -1 : 0}
              role="region"
              aria-label={`Tabel ${block.number}`}
            >
              <table className="doc-table">
                {block.headers.length > 0 && (
                  <thead>
                    <tr>
                      {block.headers.map((hNodes, hIdx) => (
                        <th key={`${key}-th-${hIdx}`} scope="col">
                          <InlineRenderer
                            nodes={hNodes}
                            keyPrefix={isMeasurePass ? `m-${key}-th-${hIdx}` : `${key}-th-${hIdx}`}
                            citationLabels={doc.citationLabels}
                            activeSelection={isMeasurePass ? null : activeSelection}
                            onSelectCitation={onSelectCitation}
                          />
                        </th>
                      ))}
                    </tr>
                  </thead>
                )}
                <tbody>
                  {block.rows.map((row, rIdx) => (
                    <tr key={`${key}-tr-${rIdx}`}>
                      {row.map((cellNodes, cIdx) => (
                        <td key={`${key}-td-${rIdx}-${cIdx}`}>
                          <InlineRenderer
                            nodes={cellNodes}
                            keyPrefix={
                              isMeasurePass
                                ? `m-${key}-td-${rIdx}-${cIdx}`
                                : `${key}-td-${rIdx}-${cIdx}`
                            }
                            citationLabels={doc.citationLabels}
                            activeSelection={isMeasurePass ? null : activeSelection}
                            onSelectCitation={onSelectCitation}
                          />
                        </td>
                      ))}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </figure>
        );
    }
  };

  const isMobileFluid = containerWidth < MOBILE_BREAKPOINT_PX;
  const pageScale = isMobileFluid
    ? 1
    : Math.min(1, Math.max(0.55, (containerWidth - 16) / A4_WIDTH_PX));

  const wrapA4Sheet = (
    sheetKey: string,
    content: React.ReactNode,
    extraClass = ""
  ) => {
    const presetClass = isProposal1 ? " is-proposal-1" : "";
    if (isMobileFluid) {
      return (
        <div key={sheetKey} className={`a4-sheet is-mobile-fluid${presetClass}${extraClass}`}>
          {content}
        </div>
      );
    }
    return (
      <div
        key={sheetKey}
        className="a4-sheet-slot"
        style={{
          width: `${Math.round(A4_WIDTH_PX * pageScale)}px`,
          minHeight: `${Math.round(A4_HEIGHT_PX * pageScale)}px`,
        }}
      >
        <div
          className={`a4-sheet${presetClass}${extraClass}`}
          style={{
            transform: pageScale < 0.999 ? `scale(${pageScale})` : undefined,
          }}
        >
          {content}
        </div>
      </div>
    );
  };

  return (
    <div
      ref={hostRef}
      className={`a4-document-stack${isProposal1 ? " preset-proposal-1" : ""}`}
      aria-labelledby="doc-main-title"
    >
      {/* Off-screen exact printable measurement column */}
      <div
        ref={measureRef}
        className={`a4-measure-sandbox manuscript-body${isProposal1 ? " is-proposal-1" : ""}`}
        aria-hidden="true"
      >
        {flowItems.map((item) => renderFlowItem(item, true))}
      </div>

      {/* Sheet 1: Polinema A4 Cover Page */}
      {wrapA4Sheet(
        "sheet-cover",
        <section className="a4-cover-sheet" aria-label="Halaman Sampul">
          <div className="cover-top">
            <h1 id="doc-main-title" className="cover-title">
              {isProposal1 ? doc.meta.title : doc.meta.title.toUpperCase()}
            </h1>
            <p className="cover-type">{doc.meta.shortTitle.toUpperCase()}</p>
            <div className="cover-author-block">
              <p className="cover-author-label">Oleh:</p>
              <p className="cover-author-name">
                {doc.meta.author}
                {doc.meta.nim ? `   NIM. ${doc.meta.nim}` : ""}
              </p>
            </div>
          </div>

          {doc.meta.logoUrl && (
            <img
              src={doc.meta.logoUrl}
              alt={`Logo ${doc.meta.institution || "Institusi"}`}
              width={136}
              height={136}
              fetchPriority="high"
              className="cover-logo"
            />
          )}

          <div className="cover-bottom">
            <p className="cover-inst-line">
              {doc.meta.programStudi ||
                "PROGRAM STUDI SARJANA TERAPAN TEKNIK INFORMATIKA"}
            </p>
            <p className="cover-inst-line">
              {doc.meta.jurusan || "JURUSAN TEKNOLOGI INFORMASI"}
            </p>
            <p className="cover-inst-line">
              {(doc.meta.institution || "POLITEKNIK NEGERI MALANG").toUpperCase()}
            </p>
            <p className="cover-inst-line">{doc.meta.year || 2026}</p>

            <div className="monograph-parity-bar">
              <span>
                {isProposal1
                  ? "A4 • Margin 3,17-3,20-2,80-3,12 cm"
                  : "A4 • Margin 4-3-3-3 cm"}
              </span>
              <span>Sitasi: {isProposal1 ? "APA/Harvard" : "Harvard"}</span>
              <span>{doc.bibliography.length} PDF Terverifikasi</span>
              <span>Hash: {doc.sourceHash}</span>
            </div>
          </div>
        </section>,
        " is-cover-sheet"
      )}

      {/* Paginated A4 Content Sheets */}
      {sheets.map((sheet, sheetIdx) =>
        wrapA4Sheet(
          `sheet-${sheetIdx}`,
          <article className="a4-content-sheet" aria-label={`Halaman ${sheet.pageNumberLabel}`}>
            <span className="a4-page-number" aria-hidden="true">
              {sheet.pageNumberLabel}
            </span>
            <div className="manuscript-body">
              {sheet.items.map((item) => renderFlowItem(item, false))}
            </div>
          </article>
        )
      )}
    </div>
  );
};
