import { useState } from "react";
import type { Message } from "../types/api";
import { DocumentDialog, InlineMarkdown } from "./DocumentDialog";

/** One chat message. Feedback appears only when onFeedback is given. */
export function MessageView({
  message,
  onFeedback,
}: {
  message: Message;
  onFeedback?: (helpful: boolean) => void;
}) {
  const [openDocument, setOpenDocument] = useState<string | null>(null);
  const { reply } = message;

  if (!reply) {
    return (
      <div className="ml-auto w-fit max-w-[85%] rounded-lg bg-teal-800 px-4 py-2.5 break-words whitespace-pre-wrap text-white">
        {message.content}
      </div>
    );
  }

  const hasSeveralSources = reply.sources.length > 1;
  return (
    <div className="panel max-w-[95%] px-4 py-3 sm:max-w-[85%]">
      <p className="whitespace-pre-wrap">{reply.message}</p>

      {reply.steps.length > 0 && (
        <ol className="mt-3 space-y-2">
          {reply.steps.map((step, index) => (
            <li key={index}>
              {/* The ticks only help the reader keep their place, so they are not saved. */}
              <label className="flex cursor-pointer gap-3">
                <input type="checkbox" className="peer mt-1 size-4 shrink-0 accent-teal-800" />
                <span className="min-w-0 break-words peer-checked:text-slate-500">
                  {index + 1}. <InlineMarkdown text={step.text} />
                  {hasSeveralSources && (
                    <span className="ml-1 text-xs text-slate-600">({step.document_id})</span>
                  )}
                </span>
              </label>
            </li>
          ))}
        </ol>
      )}

      {reply.sources.length > 0 && (
        <div className="mt-3 border-t border-slate-200 pt-2 text-sm">
          <span className="text-slate-600">Based on: </span>
          {reply.sources.map((source, index) => (
            <span key={source.document_id}>
              {index > 0 && ", "}
              <button
                className="link text-left"
                onClick={() => setOpenDocument(source.document_id)}
              >
                {source.title}
                {hasSeveralSources && ` (${source.document_id})`}
              </button>
            </span>
          ))}
        </div>
      )}

      {onFeedback && reply.steps.length > 0 && (
        <div className="mt-3 flex items-center gap-2 text-sm">
          <span className="text-slate-600">Did this help?</span>
          {[true, false].map((value) => (
            <button
              key={String(value)}
              aria-pressed={message.helpful === value}
              className="button-quiet py-1 aria-pressed:border-teal-800 aria-pressed:bg-teal-50 aria-pressed:text-teal-900"
              onClick={() => onFeedback(value)}
            >
              {value ? "Yes" : "No"}
            </button>
          ))}
        </div>
      )}

      {openDocument && <DocumentDialog id={openDocument} onClose={() => setOpenDocument(null)} />}
    </div>
  );
}
