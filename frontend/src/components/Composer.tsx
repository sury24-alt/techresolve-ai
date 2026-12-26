import { useState } from "react";

const MAX_LENGTH = 2000;

/** The message box. Keeps the text if sending fails, so nothing has to be typed again. */
export function Composer({
  busy,
  onSend,
}: {
  busy: boolean;
  onSend: (text: string) => Promise<boolean>;
}) {
  const [text, setText] = useState("");

  async function send() {
    const message = text.trim();
    if (!message || busy) return;
    if (await onSend(message)) setText("");
  }

  return (
    <form
      className="flex items-end gap-2"
      onSubmit={(event) => {
        event.preventDefault();
        void send();
      }}
    >
      <textarea
        aria-label="Your message"
        placeholder="Describe the problem, and copy any error code"
        className="field max-h-40 min-h-11 resize-none [field-sizing:content]"
        rows={1}
        maxLength={MAX_LENGTH}
        value={text}
        readOnly={busy}
        onChange={(event) => setText(event.target.value)}
        onKeyDown={(event) => {
          // Enter sends and Shift+Enter starts a new line. While typing with an input method
          // such as Telugu, Enter only confirms the word.
          if (event.key === "Enter" && !event.shiftKey && !event.nativeEvent.isComposing) {
            event.preventDefault();
            void send();
          }
        }}
      />
      <button className="button h-11" disabled={busy || !text.trim()}>
        Send
      </button>
    </form>
  );
}
