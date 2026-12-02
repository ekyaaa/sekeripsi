import katex from "katex";
import React from "react";
import type {
  ActiveCitationSelection,
  CitationLabelEntry,
  InlineNode,
} from "../types";

interface InlineRendererProps {
  nodes: InlineNode[];
  keyPrefix: string;
  citationLabels?: Record<string, CitationLabelEntry>;
  activeSelection: ActiveCitationSelection | null;
  onSelectCitation: (instanceId: string, evidenceIds: string[]) => void;
}

function formatHarvardParenthetical(
  keys: string[],
  labels?: Record<string, CitationLabelEntry>
): string {
  const parts = keys.map((k) => labels?.[k]?.parenthetical ?? k);
  return `(${parts.join("; ")})`;
}

function formatHarvardNarrative(
  keys: string[],
  labels?: Record<string, CitationLabelEntry>
): string {
  const parts = keys.map((k) => labels?.[k]?.narrative ?? k);
  return parts.join("; ");
}

function handleInlineKeyDown(
  e: React.KeyboardEvent,
  action: () => void
): void {
  if (e.key === "Enter" || e.key === " ") {
    e.preventDefault();
    action();
  }
}

export const InlineRenderer: React.FC<InlineRendererProps> = ({
  nodes,
  keyPrefix,
  citationLabels,
  activeSelection,
  onSelectCitation,
}) => {
  return (
    <>
      {nodes.map((node, idx) => {
        const nodeKey = `${keyPrefix}-${idx}`;
        switch (node.type) {
          case "text":
            return <React.Fragment key={nodeKey}>{node.value}</React.Fragment>;

          case "italic":
            return (
              <em key={nodeKey}>
                <InlineRenderer
                  nodes={node.children}
                  keyPrefix={nodeKey}
                  citationLabels={citationLabels}
                  activeSelection={activeSelection}
                  onSelectCitation={onSelectCitation}
                />
              </em>
            );

          case "bold":
            return (
              <strong key={nodeKey}>
                <InlineRenderer
                  nodes={node.children}
                  keyPrefix={nodeKey}
                  citationLabels={citationLabels}
                  activeSelection={activeSelection}
                  onSelectCitation={onSelectCitation}
                />
              </strong>
            );

          case "code":
            return (
              <code key={nodeKey} className="inline-code">
                <InlineRenderer
                  nodes={node.children}
                  keyPrefix={nodeKey}
                  citationLabels={citationLabels}
                  activeSelection={activeSelection}
                  onSelectCitation={onSelectCitation}
                />
              </code>
            );

          case "math_inline": {
            let html = "";
            try {
              html = katex.renderToString(node.value, {
                throwOnError: false,
                displayMode: false,
              });
            } catch {
              return <span key={nodeKey}>{node.value}</span>;
            }
            return <span key={nodeKey} dangerouslySetInnerHTML={{ __html: html }} />;
          }

          case "ref":
            return (
              <a key={nodeKey} href={`#${node.label}`} className="doc-ref-link">
                {node.value}
              </a>
            );

          case "citation": {
            const label = formatHarvardParenthetical(node.keys, citationLabels);
            const isActive = activeSelection?.instanceId === nodeKey;
            const trigger = () => onSelectCitation(nodeKey, node.evidenceIds);
            return (
              <span
                key={nodeKey}
                role="button"
                tabIndex={0}
                className={`cite-inline-trigger${isActive ? " is-active" : ""}`}
                aria-pressed={isActive}
                aria-label={`Buka bukti PDF untuk sitasi ${label}`}
                onClick={trigger}
                onKeyDown={(e) => handleInlineKeyDown(e, trigger)}
              >
                {label}
              </span>
            );
          }

          case "narrative_citation": {
            const label = formatHarvardNarrative(node.keys, citationLabels);
            const isActive = activeSelection?.instanceId === nodeKey;
            const trigger = () => onSelectCitation(nodeKey, node.evidenceIds);
            return (
              <span
                key={nodeKey}
                role="button"
                tabIndex={0}
                className={`cite-inline-trigger is-narrative${isActive ? " is-active" : ""}`}
                aria-pressed={isActive}
                aria-label={`Buka bukti PDF untuk sitasi ${label}`}
                onClick={trigger}
                onKeyDown={(e) => handleInlineKeyDown(e, trigger)}
              >
                {label}
              </span>
            );
          }

          case "claim_citation": {
            const label = formatHarvardParenthetical(node.keys, citationLabels);
            const isActive = activeSelection?.instanceId === nodeKey;
            const trigger = () => onSelectCitation(nodeKey, node.evidenceIds);
            return (
              <span
                key={nodeKey}
                role="button"
                tabIndex={0}
                className={`cite-claim-inline${isActive ? " is-active" : ""}`}
                aria-pressed={isActive}
                aria-label={`Lihat bukti PDF untuk klaim tersitasi ${label}`}
                onClick={trigger}
                onKeyDown={(e) => handleInlineKeyDown(e, trigger)}
              >
                <InlineRenderer
                  nodes={node.children}
                  keyPrefix={`${nodeKey}-c`}
                  citationLabels={citationLabels}
                  activeSelection={activeSelection}
                  onSelectCitation={onSelectCitation}
                />{" "}
                <span className="cite-claim-tag">{label}</span>
              </span>
            );
          }
        }
      })}
    </>
  );
};
