import { AnimatePresence, motion } from "framer-motion";
import { useEffect, useState } from "react";

const STATUS_MESSAGES = [
  "Inspecting domain entropy...",
  "Checking SSL validity...",
  "Scanning known blacklists...",
  "Menelusuri jejak subdomain...",
  "Menghitung skor risiko...",
];

function NewspaperRollIcon() {
  return (
    <svg viewBox="0 0 64 64" fill="none" stroke="currentColor" strokeWidth="2">
      <rect x="10" y="16" width="44" height="32" rx="2" />
      <line x1="16" y1="24" x2="48" y2="24" />
      <line x1="16" y1="30" x2="40" y2="30" />
      <line x1="16" y1="36" x2="44" y2="36" />
      <line x1="16" y1="42" x2="34" y2="42" />
      <circle cx="12" cy="16" r="4" />
      <circle cx="52" cy="48" r="4" />
    </svg>
  );
}

function DetectiveIcon() {
  return (
    <svg viewBox="0 0 64 64" fill="currentColor">
      <ellipse cx="32" cy="18" rx="10" ry="11" />
      <path d="M14 52c0-12 8-20 18-20s18 8 18 20z" />
      <circle cx="48" cy="34" r="9" fill="none" stroke="currentColor" strokeWidth="2.5" />
      <line x1="54.5" y1="40.5" x2="60" y2="46" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" />
    </svg>
  );
}

export default function ProcessingAnimation() {
  const [statusIndex, setStatusIndex] = useState(0);

  useEffect(() => {
    const interval = setInterval(() => {
      setStatusIndex((i) => (i + 1) % STATUS_MESSAGES.length);
    }, 900);
    return () => clearInterval(interval);
  }, []);

  return (
    <motion.div
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      exit={{ opacity: 0 }}
      className="paper-texture newspaper-border-full rounded-sm p-10 max-w-2xl mx-auto text-center relative overflow-hidden"
      role="status"
      aria-live="polite"
    >
      <motion.div
        animate={{ rotate: 360 }}
        transition={{ duration: 2.4, repeat: Infinity, ease: "linear" }}
        className="mx-auto mb-6 w-16 h-16 text-ink-black/80"
      >
        <NewspaperRollIcon />
      </motion.div>

      <motion.div
        className="mx-auto w-14 h-14 text-ink-black mb-4"
        animate={{ x: [-10, 10, -10] }}
        transition={{ duration: 1.6, repeat: Infinity, ease: "easeInOut" }}
      >
        <DetectiveIcon />
      </motion.div>

      <p className="font-headline text-xl font-bold text-ink-black mb-2">
        Detektif sedang menyelidiki&hellip;
      </p>

      <AnimatePresence mode="wait">
        <motion.p
          key={statusIndex}
          initial={{ opacity: 0, y: 6 }}
          animate={{ opacity: 1, y: 0 }}
          exit={{ opacity: 0, y: -6 }}
          transition={{ duration: 0.25 }}
          className="font-mono text-sm text-ink-muted"
        >
          {STATUS_MESSAGES[statusIndex]}
        </motion.p>
      </AnimatePresence>
    </motion.div>
  );
}
