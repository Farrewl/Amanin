import { AnimatePresence, motion } from "framer-motion";
import { useScanner } from "../../context/ScannerContext";
import UrlInputBox from "../scanner/UrlInputBox";
import ProcessingAnimation from "../scanner/ProcessingAnimation";
import ResultOverlay from "../scanner/ResultOverlay";

/**
 * UrlDetector — versi terintegrasi dari "UrlDetectiveScanner.jsx" pada
 * Prompt 2. Murni orkestrasi state (idle -> processing -> success/error);
 * markup & animasi masing-masing state hidup di components/scanner/*.
 */
export default function UrlDetector() {
  const { state, result, error, scan, reset } = useScanner();

  return (
    <section className="px-4">
      <AnimatePresence mode="wait">
        {state === "idle" && <UrlInputBox key="idle" onSubmit={scan} />}

        {state === "processing" && <ProcessingAnimation key="processing" />}

        {state === "success" && result && (
          <ResultOverlay key="success" result={result} onReset={reset} />
        )}

        {state === "error" && (
          <motion.div
            key="error"
            initial={{ opacity: 0, y: 12 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -12 }}
            className="paper-texture newspaper-border-full rounded-sm p-8 max-w-2xl mx-auto text-center"
          >
            <p className="font-headline text-xl font-bold text-stamp-danger mb-2">
              Penyelidikan gagal
            </p>
            <p className="font-mono text-sm text-ink-muted mb-6">{error}</p>
            <button
              type="button"
              onClick={reset}
              className="bg-ink-black text-vintage-paper font-headline font-bold uppercase tracking-wider px-6 py-3 rounded-sm hover:bg-stamp-danger transition-colors"
            >
              Coba Lagi
            </button>
          </motion.div>
        )}
      </AnimatePresence>
    </section>
  );
}
