export interface DocumentIndexEntry {
  slug: string;
  title: string;
  shortTitle: string;
  type: string;
  academicStatus?: string | null;
  academicStatusLabel?: string | null;
  order: number;
  sourceHash: string;
  citationCount: number;
  evidenceCount: number;
  compiledPdfUrl?: string | null;
}

export interface DocumentIndex {
  documents: DocumentIndexEntry[];
}

export interface DocumentMeta {
  slug: string;
  title: string;
  shortTitle: string;
  type: string;
  academicStatus?: string | null;
  academicStatusLabel?: string | null;
  layoutPreset?: string;
  author: string;
  nim?: string;
  programStudi?: string;
  jurusan?: string;
  institution?: string;
  year?: number;
  order: number;
  logoUrl?: string | null;
  compiledPdfUrl?: string | null;
}

export interface TocEntry {
  id: string;
  level: number;
  number: string;
  title: string;
}

export interface CaptionListEntry {
  id: string;
  number: string;
  title: string;
}

export interface ApprovalPerson {
  number: string;
  role: string;
  name: string;
  nip: string;
}

export interface OfficialSigner {
  titleLine1: string;
  titleLine2: string;
  name: string;
  nip: string;
}

export interface ApprovalPageData {
  examDate: string;
  draftNotice?: string | null;
  approvers: ApprovalPerson[];
  kajur: OfficialSigner;
  kaprodi: OfficialSigner;
}

export interface DocumentFrontmatter {
  hasApprovalPage: boolean;
  hasTocPage: boolean;
  hasListOfFiguresPage: boolean;
  hasListOfTablesPage: boolean;
  coverTitleNodes?: InlineNode[] | null;
  approval?: ApprovalPageData | null;
}

export interface CompiledPagination {
  source: string;
  totalPages?: number | null;
  frontmatterPages: Record<string, string>;
  idToPage: Record<string, string>;
}

export interface PdfCitationHotspot {
  instanceId: string;
  page: number;
  citekey: string;
  evidenceIds: string[];
  left: number;
  top: number;
  width: number;
  height: number;
}

export interface PdfInternalLink {
  page: number;
  targetPage: number;
  targetTopRatio?: number | null;
  dest: string;
  left: number;
  top: number;
  width: number;
  height: number;
}

export interface PdfBibEntryAnchor {
  citekey: string;
  page: number;
  topRatio: number;
  evidenceIds: string[];
}

export interface PdfOverlayData {
  totalPages: number;
  citations: PdfCitationHotspot[];
  internalLinks: PdfInternalLink[];
  bibAnchors: PdfBibEntryAnchor[];
  idToPhysicalPage: Record<string, number>;
}

export type InlineNode =
  | { type: "text"; value: string }
  | { type: "italic"; children: InlineNode[] }
  | { type: "bold"; children: InlineNode[] }
  | { type: "code"; children: InlineNode[] }
  | { type: "math_inline"; value: string }
  | { type: "ref"; label: string; value: string }
  | { type: "citation"; keys: string[]; evidenceIds: string[] }
  | { type: "narrative_citation"; keys: string[]; evidenceIds: string[] }
  | {
      type: "claim_citation";
      children: InlineNode[];
      keys: string[];
      evidenceIds: string[];
    };

export type DocBlock =
  | {
      type: "heading";
      id: string;
      level: 1 | 2 | 3;
      number: string;
      unnumbered: boolean;
      children: InlineNode[];
    }
  | { type: "paragraph"; children: InlineNode[] }
  | { type: "blockquote"; children: InlineNode[] }
  | { type: "list"; ordered: boolean; items: InlineNode[][] }
  | {
      type: "figure";
      id: string;
      number: string;
      placeholderText?: string;
      caption: InlineNode[];
    }
  | {
      type: "table";
      id: string;
      number: number | string;
      caption: InlineNode[];
      headers: InlineNode[][];
      rows: InlineNode[][][];
    };

export interface BibEntry {
  key: string;
  type?: string;
  number: number;
  title?: string;
  author?: string;
  harvardAuthors?: string;
  harvardShort?: string;
  harvardNarrative?: string;
  journal?: string;
  booktitle?: string;
  year?: string;
  volume?: string;
  number_issue?: string;
  pages?: string;
  doi?: string;
  pdf?: string;
  defaultEvidenceId?: string;
}

export interface CitationLabelEntry {
  parenthetical: string;
  narrative: string;
}

export interface EvidenceRecord {
  citekey: string;
  pdf: string;
  page: number;
  quote: string;
  section?: string;
}

export interface LayoutSpec {
  id: string;
  name: string;
  references?: {
    technicalBaseline?: string;
    proposalLayoutReference?: string;
  };
  paper: {
    name: string;
    widthMm: number;
    heightMm: number;
    widthPx96: number;
    heightPx96: number;
  };
  marginsCm: {
    left: number;
    right: number;
    top: number;
    bottom: number;
    headerFromTop?: number;
    footerFromBottom?: number;
  };
  typography: {
    preferredFont: string;
    linuxFallbackFont?: string;
    bodySizePt: number;
    bodyLineSpacingWord: number;
    bodyBaselineStepPt: number;
    paragraphIndentCm: number;
    paragraphAfterPt: number;
    bodyAlign: string;
  };
  cover: {
    titleSizePt: number;
    titleBold: boolean;
    titleUppercase: boolean;
    subtitle: string;
    subtitleSizePt: number;
    authorSizePt: number;
    logoWidthCm: number;
    institutionSizePt: number;
    showPageNumber: boolean;
  };
  headings: {
    h1: { sizePt: number; bold: boolean; uppercase: boolean; align: string; beforePt: number; afterPt: number };
    h2: { sizePt: number; bold: boolean; align: string; beforePt: number; afterPt: number; trailingPeriod?: boolean };
    h3: { sizePt: number; bold: boolean; align: string; indentCm: number; beforePt: number; afterPt: number; trailingPeriod?: boolean };
  };
  pageNumbering: {
    preliminaryFormat: "lowerRoman" | "arabic";
    preliminaryPosition: string;
    coverCountsAsPage: number;
    coverVisibleNumber: boolean;
    bodyFormat: "arabic" | "lowerRoman";
    bodyStart: number;
    bodyPosition: string;
  };
  toc?: {
    lineSpacing: string;
    chapterBold: boolean;
    levelIndentsCm: number[];
  };
  captions: {
    numbering: "chapter" | "sequential";
    separator: "space" | "period";
    tablePosition: "top" | "bottom";
    figurePosition: "top" | "bottom";
    align: string;
    sizePt: number;
    bold: boolean;
  };
  bibliography: {
    style: string;
    hangingIndentCm: number;
    lineSpacingWord: number;
    entryGapPt: number;
  };
}

export interface SyncedDocument {
  meta: DocumentMeta;
  sourceHash: string;
  citationStyle?: string;
  layoutSpec?: LayoutSpec | null;
  frontmatter?: DocumentFrontmatter;
  compiledPagination?: CompiledPagination | null;
  pdfOverlay?: PdfOverlayData | null;
  toc: TocEntry[];
  figures?: CaptionListEntry[];
  tables?: CaptionListEntry[];
  citationNumbers: Record<string, number>;
  citationLabels?: Record<string, CitationLabelEntry>;
  blocks: DocBlock[];
  bibliography: BibEntry[];
  evidences: Record<string, EvidenceRecord>;
}

export interface ActiveCitationSelection {
  instanceId: string;
  evidenceIds: string[];
  activeIndex: number;
}

export interface HighlightRect {
  left: number;
  top: number;
  width: number;
  height: number;
}

export type HighlightMode = "text" | "area";
export type HighlightColor = "red" | "amber" | "blue";
export type HighlightCategory = "concept" | "clarity" | "typo" | "citation" | "layout";
export type RevisionStatus = "open" | "in_progress" | "resolved" | "wont_fix";
export type RevisionBackendMode = "readwrite" | "readonly" | "offline";

export interface StaticRevisionsManifest {
  generatedAt: string;
  readOnly: boolean;
  snapshots: SnapshotRecord[];
  highlights: RevisionHighlightRecord[];
}

export interface SnapshotCounts {
  open: number;
  in_progress: number;
  resolved: number;
  wont_fix: number;
}

export interface SnapshotRecord {
  id: string;
  docSlug: string;
  sourceHash: string;
  label: string;
  reviewer: string;
  sessionDate: string;
  gitCommit?: string | null;
  totalPages: number;
  pdfUrl: string;
  docUrl: string;
  pinned: boolean;
  createdAt: string;
  counts: SnapshotCounts;
}

export interface RevisionEventRecord {
  id: number;
  highlightId: string;
  eventType: "created" | "status_changed" | "edited" | "resolved";
  fromStatus?: RevisionStatus | null;
  toStatus?: RevisionStatus | null;
  note: string;
  sourceHash?: string | null;
  createdAt: string;
}

export interface RevisionHighlightSnapshotSummary {
  id: string;
  sourceHash: string;
  label: string;
  sessionDate: string;
  gitCommit?: string | null;
}

export interface RevisionHighlightRecord {
  id: string;
  snapshotId: string;
  docSlug: string;
  page: number;
  mode: HighlightMode;
  rects: HighlightRect[];
  quotedText: string;
  sectionId?: string | null;
  sectionLabel?: string | null;
  color: HighlightColor;
  category: HighlightCategory;
  reviewer: string;
  comment: string;
  status: RevisionStatus;
  resolutionNote: string;
  resolvedSourceHash?: string | null;
  createdAt: string;
  updatedAt: string;
  snapshot?: RevisionHighlightSnapshotSummary | null;
  events: RevisionEventRecord[];
}

export interface PendingHighlightDraft {
  page: number;
  mode: HighlightMode;
  rects: HighlightRect[];
  quotedText: string;
  sectionId?: string | null;
  sectionLabel?: string | null;
  anchorClientX?: number;
  anchorClientY?: number;
}
