import { useEffect, useRef } from "react";
import { useApi } from "../hooks/useApi";
import type { HelpDocument } from "../types/api";
import { ErrorNote } from "./ErrorNote";

/** Shows the knowledge base document that the assistant cited. */
export function DocumentDialog({ id, onClose }: { id: string; onClose: () => void }) {
  const dialog = useRef<HTMLDialogElement>(null);
  const { data: document, error, loading } = useApi<HelpDocument>(`/documents/${id}`);

  // showModal keeps the keyboard focus inside the dialog and closes it on Escape.
  useEffect(() => {
    dialog.current?.showModal();
  }, []);

  return (
    <dialog
      ref={dialog}
      onClose={onClose}
      aria-label={document?.title ?? "Document"}
      className="m-auto max-h-[85dvh] w-[min(42rem,calc(100vw-2rem))] overflow-y-auto rounded-lg p-5 backdrop:bg-slate-900/50 sm:p-7"
    >
      <div className="flex items-start justify-between gap-4">
        <div>
          <p className="text-sm text-slate-600">{id}</p>
          <h2 className="text-lg font-semibold">{document?.title}</h2>
        </div>
        <button className="button-quiet" onClick={() => dialog.current?.close()}>
          Close
        </button>
      </div>
      {loading && <p className="mt-4 text-slate-600">Loading…</p>}
      <ErrorNote message={error} />
      {document?.sections.map((section) => (
        <section key={section.heading} className="mt-5">
          <h3 className="font-semibold">{section.heading}</h3>
          <ul className="mt-1 space-y-1.5 text-sm leading-relaxed">
            {section.content.split("\n").map((line) => (
              <li key={line}>
                <InlineMarkdown text={line.replace(/^- /, "")} />
              </li>
            ))}
          </ul>
        </section>
      ))}
    </dialog>
  );
}

/** Renders the only two kinds of Markdown that the documents use: `code` and **bold**. */
export function InlineMarkdown({ text }: { text: string }) {
  return text.split(/(`[^`]+`|\*\*[^*]+\*\*)/).map((part, index) => {
    if (part.startsWith("`") && part.length > 2) {
      return (
        <code key={index} className="rounded bg-slate-100 px-1 py-0.5 text-[0.9em] break-words">
          {part.slice(1, -1)}
        </code>
      );
    }
    if (part.startsWith("**")) return <strong key={index}>{part.slice(2, -2)}</strong>;
    return part;
  });
}
