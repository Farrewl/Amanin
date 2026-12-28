import { useCallback, useState } from "react";
import { scanUrl } from "../services/apiService";

export const SCAN_STATE = {
  IDLE: "idle",
  PROCESSING: "processing",
  SUCCESS: "success",
  ERROR: "error",
};

/**
 * State machine kecil untuk alur: idle -> processing -> success | error.
 * Dipisah dari komponen supaya bisa dipakai ulang / dites terpisah.
 */
export function useUrlScan() {
  const [state, setState] = useState(SCAN_STATE.IDLE);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);

  const scan = useCallback(async (url) => {
    setState(SCAN_STATE.PROCESSING);
    setError(null);
    try {
      const data = await scanUrl(url);
      setResult(data);
      setState(SCAN_STATE.SUCCESS);
    } catch (err) {
      const message =
        err?.response?.data?.detail?.[0]?.msg ||
        err?.response?.data?.detail ||
        err?.message ||
        "Terjadi kesalahan saat menghubungi backend.";
      setError(typeof message === "string" ? message : "Terjadi kesalahan saat memindai URL.");
      setState(SCAN_STATE.ERROR);
    }
  }, []);

  const reset = useCallback(() => {
    setState(SCAN_STATE.IDLE);
    setResult(null);
    setError(null);
  }, []);

  return { state, result, error, scan, reset };
}
