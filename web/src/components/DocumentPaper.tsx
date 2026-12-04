import React, { useEffect, useLayoutEffect, useMemo, useRef, useState } from "react";
import type {
  ActiveCitationSelection,
  BibEntry,
  DocBlock,
  SyncedDocument,
} from "../types";
import { InlineRenderer } from "./InlineRenderer";
import { withBaseUrl } from "../utils/assetUrl";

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
    }
  | {
      kind: "bib_empty";
      key: string;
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
  const spec = doc.layoutSpec;
  const isPenelitianPreset =
    doc.meta.layoutPreset === "polinema-penelitian-proposal" ||
    spec?.id === "polinema-penelitian-proposal";
  const maxBodyHeight = A4_MAX_BODY_HEIGHT;
  const fm = doc.frontmatter;
  const hasApprovalPage = Boolean(fm?.hasApprovalPage && fm.approval);
  const hasTocPage = Boolean(fm?.hasTocPage);
  const hasLofPage = Boolean(fm?.hasListOfFiguresPage);
  const hasLotPage = Boolean(fm?.hasListOfTablesPage);
  const prelimFormat = spec?.pageNumbering.preliminaryFormat ?? "lowerRoman";
  const bodyStartsAt = spec?.pageNumbering.bodyStart ?? 1;
  const formatPrelimPage = (num: number): string =>
    prelimFormat === "lowerRoman" ? toRoman(num) : String(num);

  // Compute frontmatter pages dynamically (supports multi-page TOC/LOF/LOT and compiled LaTeX Roman/Arabic pagination)
  const MAX_FRONTLIST_ROWS_PER_PAGE = 26;
  const tocChunks = useMemo(() => {
    if (!hasTocPage) return [];
    const totalFrontRows =
      (hasApprovalPage ? 1 : 0) +
      (hasTocPage ? 1 : 0) +
      (hasLofPage ? 1 : 0) +
      (hasLotPage ? 1 : 0);
    const firstLimit = Math.max(8, MAX_FRONTLIST_ROWS_PER_PAGE - totalFrontRows);
    const chunks: Array<{ startIdx: number; entries: typeof doc.toc; isFirst: boolean }> = [];
    if (doc.toc.length <= firstLimit) {
      chunks.push({ startIdx: 0, entries: doc.toc, isFirst: true });
      return chunks;
    }
    chunks.push({ startIdx: 0, entries: doc.toc.slice(0, firstLimit), isFirst: true });
    let offset = firstLimit;
    while (offset < doc.toc.length) {
      chunks.push({
        startIdx: offset,
        entries: doc.toc.slice(offset, offset + MAX_FRONTLIST_ROWS_PER_PAGE),
        isFirst: false,
      });
      offset += MAX_FRONTLIST_ROWS_PER_PAGE;
    }
    return chunks;
  }, [hasApprovalPage, hasTocPage, hasLofPage, hasLotPage, doc.toc]);

  const frontPageNumbers = useMemo(() => {
    const compiledFm = doc.compiledPagination?.frontmatterPages;
    let cursor = spec?.pageNumbering.coverCountsAsPage ?? 1; // Cover counts as page i (unnumbered visually)
    const approvalNum = hasApprovalPage ? ++cursor : null;
    const tocStartNum = hasTocPage ? ++cursor : null;
    const tocPageCount = hasTocPage ? Math.max(1, tocChunks.length) : 0;
    if (tocPageCount > 1) {
      cursor += tocPageCount - 1;
    }
    const lofNum = hasLofPage ? ++cursor : null;
    const lotNum = hasLotPage ? ++cursor : null;

    const approval =
      compiledFm?.approval ?? (approvalNum !== null ? formatPrelimPage(approvalNum) : null);
    const toc =
      compiledFm?.toc ?? (tocStartNum !== null ? formatPrelimPage(tocStartNum) : null);
    const lof =
      compiledFm?.lof ?? (lofNum !== null ? formatPrelimPage(lofNum) : null);
    const lot =
      compiledFm?.lot ?? (lotNum !== null ? formatPrelimPage(lotNum) : null);

    return {
      approval,
      toc,
      tocStartNum,
      lof,
      lot,
      lastFrontPage: cursor,
    };
  }, [hasApprovalPage, hasTocPage, hasLofPage, hasLotPage, tocChunks.length, doc.compiledPagination, spec, prelimFormat]);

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

    if (doc.bibliography.length === 0) {
      items.push({
        kind: "bib_empty",
        key: "bib-empty",
        startsNewPage: false,
        isSubheading: false,
      });
    } else {
      doc.bibliography.forEach((entry) => {
        items.push({
          kind: "bib_item",
          key: `bib-item-${entry.key}`,
          entry,
          startsNewPage: false,
          isSubheading: false,
        });
      });
    }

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
    let arabicCounter = bodyStartsAt - 1;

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

      if ((item.kind === "block" || item.kind === "bib_heading") && item.numberingMode) {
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
  }, [flowItems, itemHeights, bodyStartsAt, maxBodyHeight]);

  // Map heading/figure/table/bibliography ID -> compiled LaTeX page if available, otherwise measured HTML page
  const idToPageMap = useMemo(() => {
    const map: Record<string, string> = {};
    sheets.forEach((sheet) => {
      sheet.items.forEach((item) => {
        if (item.kind === "bib_heading") {
          map["daftar-pustaka-heading"] = sheet.pageNumberLabel;
        } else if (item.kind === "block") {
          if (
            item.block.type === "heading" ||
            item.block.type === "figure" ||
            item.block.type === "table"
          ) {
            map[item.block.id] = sheet.pageNumberLabel;
          }
        }
      });
    });
    if (doc.compiledPagination?.idToPage) {
      Object.entries(doc.compiledPagination.idToPage).forEach(([k, v]) => {
        if (v) map[k] = v;
      });
    }
    return map;
  }, [sheets, doc.compiledPagination]);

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

    if (item.kind === "bib_empty") {
      return (
        <p key={item.key} className="bib-empty-note">
          [Draft kosong: belum ada referensi aktif yang disitasi. Daftar pustaka gaya APA dengan hanging indent 1,00 cm dan spasi 1,5 akan tampil otomatis setelah sitasi berbasis PDF lokal ditambahkan.]
        </p>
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
            {entry.doi ? ` https://doi.org/${entry.doi}` : ""}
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
              {spec?.captions.separator === "period" ? ". " : " "}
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
    const presetClass = isPenelitianPreset ? " is-polinema-penelitian" : "";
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

  const marginSummary = spec
    ? `${spec.marginsCm.left}-${spec.marginsCm.right}-${spec.marginsCm.top}-${spec.marginsCm.bottom} cm`
    : "4-3-3-3 cm";

  return (
    <div
      ref={hostRef}
      className={`a4-document-stack${isPenelitianPreset ? " preset-polinema-penelitian" : ""}`}
      aria-labelledby="doc-main-title"
    >
      {/* Off-screen exact printable measurement column */}
      <div
        ref={measureRef}
        className={`a4-measure-sandbox manuscript-body${isPenelitianPreset ? " is-polinema-penelitian" : ""}`}
        aria-hidden="true"
      >
        {flowItems.map((item) => renderFlowItem(item, true))}
      </div>

      {/* Non-printable Academic Status & Print Reference Banner */}
      <div className="draft-status-banner" role="status">
        {doc.meta.academicStatusLabel && (
          <span className="draft-status-badge">{doc.meta.academicStatusLabel}</span>
        )}
        <span className="draft-status-note">
          {doc.compiledPagination?.source === "latex"
            ? `Pratinjau HTML sinkron dengan sumber LaTeX${doc.compiledPagination.totalPages ? ` (${doc.compiledPagination.totalPages} halaman terkompilasi)` : ""}. PDF LaTeX adalah acuan cetak dan penomoran resmi.`
            : "Penomoran halaman pada pratinjau HTML bersifat perkiraan. Gunakan PDF hasil kompilasi LaTeX sebagai acuan cetak."}
        </span>
      </div>

      {/* Sheet 1: Polinema A4 Cover Page */}
      {wrapA4Sheet(
        "sheet-cover",
        <section className="a4-cover-sheet" aria-label="Halaman Sampul">
          <div className="cover-top">
            <h1 id="doc-main-title" className="cover-title">
              {fm?.coverTitleNodes && fm.coverTitleNodes.length > 0 ? (
                <InlineRenderer
                  nodes={fm.coverTitleNodes}
                  keyPrefix="cover-title"
                  citationLabels={doc.citationLabels}
                  activeSelection={null}
                  onSelectCitation={onSelectCitation}
                />
              ) : (
                doc.meta.title.toUpperCase()
              )}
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
              src={withBaseUrl(doc.meta.logoUrl)}
              alt={`Logo ${doc.meta.institution || "Institusi"}`}
              width={151}
              height={151}
              fetchPriority="high"
              className="cover-logo"
            />
          )}

          <div className="cover-bottom">
            <p className="cover-inst-line">
              {doc.meta.programStudi ||
                "PROGRAM STUDI TEKNIK INFORMATIKA"}
            </p>
            <p className="cover-inst-line">
              {doc.meta.jurusan || "JURUSAN TEKNOLOGI INFORMASI"}
            </p>
            <p className="cover-inst-line">
              {(doc.meta.institution || "POLITEKNIK NEGERI MALANG").toUpperCase()}
            </p>
            <p className="cover-inst-line">{doc.meta.year || 2026}</p>

            <div className="monograph-parity-bar">
              <span>A4 • Margin {marginSummary}</span>
              <span>Sitasi: APA</span>
              <span>{doc.bibliography.length} PDF Terverifikasi</span>
              <span>Hash: {doc.sourceHash}</span>
            </div>
          </div>
        </section>,
        " is-cover-sheet"
      )}

      {/* Sheet 2: HALAMAN PENGESAHAN */}
      {hasApprovalPage &&
        fm?.approval &&
        wrapA4Sheet(
          "sheet-approval",
          <section
            id="halaman-pengesahan"
            className="a4-approval-sheet"
            aria-label="Halaman Pengesahan"
          >
            <div className="approval-header">
              <h2 className="doc-h2 approval-heading">HALAMAN PENGESAHAN</h2>
              <p className="approval-title">{doc.meta.title.toUpperCase()}</p>
              <p className="approval-bold">Disusun oleh:</p>
              <p className="approval-bold">
                {doc.meta.author}
                {doc.meta.nim ? `   NIM. ${doc.meta.nim}` : ""}
              </p>
              <p className="approval-bold approval-exam-date">
                Proposal Skripsi ini telah diuji pada tanggal {fm.approval.examDate}
              </p>
              <p className="approval-bold">Disetujui oleh:</p>
            </div>

            <div className="approval-approvers">
              {fm.approval.approvers.map((person) => (
                <div key={person.number} className="approval-row">
                  <span className="approval-num">{person.number}.</span>
                  <span className="approval-role">{person.role}</span>
                  <span className="approval-colon">:</span>
                  <div className="approval-person-detail">
                    <div className="approval-person-name approval-name-underline">
                      {person.name}
                    </div>
                    <div className="approval-person-nip-row">
                      <span>NIP. {person.nip}</span>
                      <span className="approval-sign-dots" aria-hidden="true">
                        ...........................
                      </span>
                    </div>
                  </div>
                </div>
              ))}
            </div>

            <div className="approval-signoff">
              <p className="approval-mengetahui">Mengetahui,</p>
              <div className="approval-officials-grid">
                <div className="approval-official">
                  <p>{fm.approval.kajur.titleLine1}</p>
                  <p>{fm.approval.kajur.titleLine2}</p>
                  <div className="approval-sign-space" aria-hidden="true" />
                  <p className="approval-name-underline">{fm.approval.kajur.name}</p>
                  <p>NIP. {fm.approval.kajur.nip}</p>
                </div>
                <div className="approval-official">
                  <p>{fm.approval.kaprodi.titleLine1}</p>
                  <p>{fm.approval.kaprodi.titleLine2}</p>
                  <div className="approval-sign-space" aria-hidden="true" />
                  <p className="approval-name-underline">{fm.approval.kaprodi.name}</p>
                  <p>NIP. {fm.approval.kaprodi.nip}</p>
                </div>
              </div>
              {fm.approval.draftNotice && (
                <p className="approval-draft-note">[{fm.approval.draftNotice}]</p>
              )}
            </div>

            {frontPageNumbers.approval && (
              <span className="a4-page-number-bottom" aria-hidden="true">
                {frontPageNumbers.approval}
              </span>
            )}
          </section>,
          " is-cover-sheet"
        )}

      {/* Sheet 3..: DAFTAR ISI (supports multi-page TOC and Roman/Arabic labels) */}
      {hasTocPage &&
        tocChunks.map((chunk, chunkIdx) => {
          const tocSheetPageLabel =
            chunkIdx === 0 && frontPageNumbers.toc
              ? frontPageNumbers.toc
              : frontPageNumbers.tocStartNum !== null
                ? formatPrelimPage(frontPageNumbers.tocStartNum + chunkIdx)
                : null;
          const isLastChunk = chunkIdx === tocChunks.length - 1;
          return wrapA4Sheet(
            `sheet-toc-${chunkIdx}`,
            <section
              id={chunk.isFirst ? "daftar-isi" : undefined}
              className="a4-frontlist-sheet"
              aria-label={chunk.isFirst ? "Daftar Isi" : `Daftar Isi (Lanjutan ${chunkIdx + 1})`}
            >
              {chunk.isFirst && <h2 className="doc-h2">DAFTAR ISI</h2>}
              <ul className="frontlist-rows">
                {chunk.isFirst && frontPageNumbers.approval && (
                  <li className="frontlist-row is-level-1">
                    <a href="#halaman-pengesahan" className="frontlist-link">
                      <span className="frontlist-label">HALAMAN PENGESAHAN</span>
                      <span className="frontlist-dots" aria-hidden="true" />
                      <span className="frontlist-page">{frontPageNumbers.approval}</span>
                    </a>
                  </li>
                )}
                {chunk.isFirst && frontPageNumbers.toc && (
                  <li className="frontlist-row is-level-1">
                    <a href="#daftar-isi" className="frontlist-link">
                      <span className="frontlist-label">DAFTAR ISI</span>
                      <span className="frontlist-dots" aria-hidden="true" />
                      <span className="frontlist-page">{frontPageNumbers.toc}</span>
                    </a>
                  </li>
                )}
                {chunk.isFirst && frontPageNumbers.lof && (
                  <li className="frontlist-row is-level-1">
                    <a href="#daftar-gambar" className="frontlist-link">
                      <span className="frontlist-label">DAFTAR GAMBAR</span>
                      <span className="frontlist-dots" aria-hidden="true" />
                      <span className="frontlist-page">{frontPageNumbers.lof}</span>
                    </a>
                  </li>
                )}
                {chunk.isFirst && frontPageNumbers.lot && (
                  <li className="frontlist-row is-level-1">
                    <a href="#daftar-tabel" className="frontlist-link">
                      <span className="frontlist-label">DAFTAR TABEL</span>
                      <span className="frontlist-dots" aria-hidden="true" />
                      <span className="frontlist-page">{frontPageNumbers.lot}</span>
                    </a>
                  </li>
                )}
                {chunk.entries.map((entry) => (
                  <li
                    key={`page-toc-${entry.id}`}
                    className={`frontlist-row is-level-${entry.level}`}
                  >
                    <a href={`#${entry.id}`} className="frontlist-link">
                      <span className="frontlist-label">
                        {entry.number ? `${entry.number} ` : ""}
                        {entry.title}
                      </span>
                      <span className="frontlist-dots" aria-hidden="true" />
                      <span className="frontlist-page">
                        {idToPageMap[entry.id] ?? ""}
                      </span>
                    </a>
                  </li>
                ))}
                {isLastChunk && (
                  <li className="frontlist-row is-level-1">
                    <a href="#daftar-pustaka-heading" className="frontlist-link">
                      <span className="frontlist-label">DAFTAR PUSTAKA</span>
                      <span className="frontlist-dots" aria-hidden="true" />
                      <span className="frontlist-page">
                        {idToPageMap["daftar-pustaka-heading"] ?? ""}
                      </span>
                    </a>
                  </li>
                )}
              </ul>

              {tocSheetPageLabel && (
                <span className="a4-page-number-bottom" aria-hidden="true">
                  {tocSheetPageLabel}
                </span>
              )}
            </section>
          );
        })}

      {/* Sheet 4: DAFTAR GAMBAR */}
      {hasLofPage &&
        wrapA4Sheet(
          "sheet-lof",
          <section
            id="daftar-gambar"
            className="a4-frontlist-sheet"
            aria-label="Daftar Gambar"
          >
            <h2 className="doc-h2">DAFTAR GAMBAR</h2>
            {doc.figures && doc.figures.length > 0 ? (
              <ul className="frontlist-rows">
                {doc.figures.map((fig) => (
                  <li key={`lof-${fig.id}`} className="frontlist-row is-caption-row">
                    <a href={`#${fig.id}`} className="frontlist-link">
                      <span className="frontlist-label">
                        Gambar {fig.number} {fig.title}
                      </span>
                      <span className="frontlist-dots" aria-hidden="true" />
                      <span className="frontlist-page">
                        {idToPageMap[fig.id] ?? ""}
                      </span>
                    </a>
                  </li>
                ))}
              </ul>
            ) : (
              <p className="frontlist-empty">Belum ada gambar pada dokumen ini.</p>
            )}

            {frontPageNumbers.lof && (
              <span className="a4-page-number-bottom" aria-hidden="true">
                {frontPageNumbers.lof}
              </span>
            )}
          </section>
        )}

      {/* Sheet 5: DAFTAR TABEL */}
      {hasLotPage &&
        wrapA4Sheet(
          "sheet-lot",
          <section
            id="daftar-tabel"
            className="a4-frontlist-sheet"
            aria-label="Daftar Tabel"
          >
            <h2 className="doc-h2">DAFTAR TABEL</h2>
            {doc.tables && doc.tables.length > 0 ? (
              <ul className="frontlist-rows">
                {doc.tables.map((tbl) => (
                  <li key={`lot-${tbl.id}`} className="frontlist-row is-caption-row">
                    <a href={`#${tbl.id}`} className="frontlist-link">
                      <span className="frontlist-label">
                        Tabel {tbl.number} {tbl.title}
                      </span>
                      <span className="frontlist-dots" aria-hidden="true" />
                      <span className="frontlist-page">
                        {idToPageMap[tbl.id] ?? ""}
                      </span>
                    </a>
                  </li>
                ))}
              </ul>
            ) : (
              <p className="frontlist-empty">Belum ada tabel pada dokumen ini.</p>
            )}

            {frontPageNumbers.lot && (
              <span className="a4-page-number-bottom" aria-hidden="true">
                {frontPageNumbers.lot}
              </span>
            )}
          </section>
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
