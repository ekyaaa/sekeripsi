import type { HighlightCategory, HighlightColor, RevisionStatus } from "../types";

export const CATEGORY_OPTIONS: Array<{
  value: HighlightCategory;
  label: string;
  shortLabel: string;
  defaultColor: HighlightColor;
}> = [
  { value: "concept", label: "Salah / Konsep", shortLabel: "Konsep", defaultColor: "red" },
  { value: "clarity", label: "Perlu Diperjelas", shortLabel: "Kejelasan", defaultColor: "amber" },
  { value: "typo", label: "Typo / Bahasa", shortLabel: "Typo", defaultColor: "blue" },
  { value: "citation", label: "Sitasi / Bukti", shortLabel: "Sitasi", defaultColor: "red" },
  { value: "layout", label: "Tata Letak / Tabel", shortLabel: "Layout", defaultColor: "blue" },
];

export const COLOR_OPTIONS: Array<{ value: HighlightColor; label: string }> = [
  { value: "red", label: "Merah (Salah / Kritis)" },
  { value: "amber", label: "Kuning (Perlu Diperjelas)" },
  { value: "blue", label: "Biru (Typo / Format)" },
];

export const STATUS_OPTIONS: Array<{ value: RevisionStatus; label: string }> = [
  { value: "open", label: "Open" },
  { value: "in_progress", label: "In Progress" },
  { value: "resolved", label: "Resolved" },
  { value: "wont_fix", label: "Diabaikan" },
];

export const REVIEWER_PRESETS = ["Dospem 1", "Dospem 2", "Penguji"];

export function getCategoryShortLabel(category: HighlightCategory): string {
  return CATEGORY_OPTIONS.find((item) => item.value === category)?.shortLabel ?? category;
}

export function getStatusLabel(status: RevisionStatus): string {
  return STATUS_OPTIONS.find((item) => item.value === status)?.label ?? status;
}
