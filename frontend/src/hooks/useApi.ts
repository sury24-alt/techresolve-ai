import { useCallback, useEffect, useState } from "react";
import { api, messageOf } from "../services/api";

interface Result<T> {
  path: string | null;
  data?: T;
  error?: string;
}

/** Loads data from the API when the page opens and whenever the path changes. */
export function useApi<T>(path: string | null) {
  const [result, setResult] = useState<Result<T>>({ path: null });
  const [version, setVersion] = useState(0);

  useEffect(() => {
    if (path === null) return;
    // Ignore a slow reply if the user has moved on to something else.
    let current = true;
    api.get<T>(path).then(
      (data) => current && setResult({ path, data }),
      (error) => current && setResult({ path, error: messageOf(error) }),
    );
    return () => {
      current = false;
    };
  }, [path, version]);

  const reload = useCallback(() => setVersion((value) => value + 1), []);
  const setData = useCallback((data: T) => setResult({ path, data }), [path]);
  // After the path changes, the old result must not show under the new address.
  const fresh = result.path === path ? result : undefined;
  return {
    data: fresh?.data,
    error: fresh?.error,
    loading: path !== null && !fresh,
    reload,
    setData,
  };
}
