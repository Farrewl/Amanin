import { motion } from "framer-motion";

const RISK_CONFIG = {
  SAFE: {
    label: "CLEARED / AMAN",
    colorClass: "text-stamp-safe border-stamp-safe",
    bg: "bg-stamp-safe/5",
    headline: "Detektif mengangguk puas.",
  },
  SUSPICIOUS: {
    label: "SUSPICIOUS",
    colorClass: "text-stamp-warning border-stamp-warning",
    bg: "bg-stamp-warning/5",
    headline: "Lampu sorot menyala kuning.",
  },
  HIGH: {
    label: "MALICIOUS / PHISHING",
    colorClass: "text-stamp-danger border-stamp-danger",
    bg: "bg-stamp-danger/5",
    headline: "Sirene berbunyi — bahaya tinggi!",
  },
};

export default function ResultOverlay({ result, onReset }) {
  const config = RISK_CONFIG[result.risk_level] ?? RISK_CONFIG.SUSPICIOUS;
  const isHigh = result.risk_level === "HIGH";

  return (
    <motion.div
      initial={{ opacity: 0, scale: 0.96 }}
      animate={{ opacity: 1, scale: 1 }}
      exit={{ opacity: 0, scale: 0.96 }}
      className={`paper-texture newspaper-border-full rounded-sm p-6 md:p-8 max-w-2xl mx-auto relative ${config.bg} ${
        isHigh ? "animate-siren" : ""
      }`}
    >
      <p className="font-mono text-[11px] text-ink-muted break-all mb-1">{result.url}</p>
      <p className="font-headline text-lg font-bold text-ink-black mb-5">{config.headline}</p>

      <div className="flex items-center justify-between flex-wrap gap-4 mb-6">
        <div className={`stamp-effect ${config.colorClass}`}>{config.label}</div>
        <div className="text-right">
          <p className="font-mono text-[11px] uppercase tracking-widest text-ink-muted">Threat Score</p>
          <p className={`font-headline text-4xl font-black leading-none ${config.colorClass}`}>
            {result.threat_score}
            <span className="text-base align-top">/100</span>
          </p>
        </div>
      </div>

      <div className="text-left border-t border-ink-black/15 pt-4">
        <p className="font-mono text-[11px] uppercase tracking-widest text-ink-muted mb-2">
          Catatan Investigasi
        </p>
        <ul className="space-y-1.5">
          {result.detected_features.map((feature, idx) => (
            <li key={idx} className="font-mono text-sm text-ink-black flex gap-2">
              <span className="text-ink-muted shrink-0">—</span>
              <span>{feature}</span>
            </li>
          ))}
        </ul>
      </div>

      <button
        type="button"
        onClick={onReset}
        className="mt-6 w-full bg-ink-black text-vintage-paper font-headline font-bold uppercase tracking-wider px-6 py-3 rounded-sm hover:bg-ink-muted active:scale-[0.99] transition-all"
      >
        Scan Another Link
      </button>
    </motion.div>
  );
}
