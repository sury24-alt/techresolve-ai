import { useEffect, useState } from "react";

const DELAY_MS = 3000;

/** Explains a long wait. The free server sleeps when nobody uses it. */
export function SlowServerNote() {
  const [isSlow, setIsSlow] = useState(false);

  useEffect(() => {
    const timer = setTimeout(() => setIsSlow(true), DELAY_MS);
    return () => clearTimeout(timer);
  }, []);

  if (!isSlow) return null;
  return (
    <output className="block text-sm text-slate-700">
      The server was asleep and is starting. This can take a minute.
    </output>
  );
}
