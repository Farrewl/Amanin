import { createContext, useContext } from "react";
import { useUrlScan } from "../hooks/useUrlScan";

const ScannerContext = createContext(null);

export function ScannerProvider({ children }) {
  const scanner = useUrlScan();
  return <ScannerContext.Provider value={scanner}>{children}</ScannerContext.Provider>;
}

export function useScanner() {
  const ctx = useContext(ScannerContext);
  if (!ctx) {
    throw new Error("useScanner must be used within a <ScannerProvider>");
  }
  return ctx;
}
