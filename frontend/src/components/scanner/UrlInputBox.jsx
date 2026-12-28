import { motion } from "framer-motion";
import { useState } from "react";

function MagnifierIcon() {
  return (
    <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5">
      <circle cx="11" cy="11" r="7" />
      <line x1="21" y1="21" x2="16.65" y2="16.65" />
    </svg>
  );
}

export default function UrlInputBox({ onSubmit }) {
  const [value, setValue] = useState("");
  const [touched, setTouched] = useState(false);

  const isEmpty = value.trim().length === 0;

  const handleSubmit = (e) => {
    e.preventDefault();
    setTouched(true);
    if (!isEmpty) onSubmit(value.trim());
  };

  return (
    <motion.form
      initial={{ opacity: 0, y: 12 }}
      animate={{ opacity: 1, y: 0 }}
      exit={{ opacity: 0, y: -12 }}
      onSubmit={handleSubmit}
      className="paper-texture newspaper-border-full rounded-sm p-6 md:p-10 max-w-2xl mx-auto"
      noValidate
    >
      <p className="font-mono text-[11px] uppercase tracking-[0.25em] text-stamp-danger mb-2">
        Investigasi Mendesak
      </p>
      <h2 className="font-headline text-2xl md:text-3xl font-bold text-ink-black mb-5 leading-snug">
        Curigai sebuah tautan? Serahkan pada detektif kami.
      </h2>

      <label htmlFor="url-input" className="sr-only">
        URL yang ingin diperiksa
      </label>
      <div className="flex flex-col sm:flex-row gap-3">
        <input
          id="url-input"
          type="text"
          value={value}
          onChange={(e) => setValue(e.target.value)}
          placeholder="https://contoh-tautan-mencurigakan.com"
          className="flex-1 bg-vintage-paper-dark border-2 border-ink-black/70 rounded-sm px-4 py-3 font-mono text-sm text-ink-black placeholder:text-ink-muted/60 focus:outline-none focus:border-stamp-danger transition-colors"
          autoComplete="off"
          spellCheck={false}
        />
        <button
          type="submit"
          className="bg-ink-black text-vintage-paper font-headline font-bold uppercase tracking-wider px-6 py-3 rounded-sm hover:bg-stamp-danger active:scale-[0.98] transition-all flex items-center justify-center gap-2 whitespace-nowrap"
        >
          <MagnifierIcon />
          Investigate Link
        </button>
      </div>
      {touched && isEmpty && (
        <p className="mt-2 font-mono text-xs text-stamp-danger">Masukkan URL terlebih dahulu.</p>
      )}
    </motion.form>
  );
}
