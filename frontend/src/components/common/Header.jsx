export default function Header() {
  const today = new Date().toLocaleDateString("id-ID", {
    weekday: "long",
    year: "numeric",
    month: "long",
    day: "numeric",
  });

  return (
    <header className="paper-texture newspaper-border px-6 py-5 text-center">
      <div className="flex items-center justify-between text-[10px] md:text-xs font-mono uppercase tracking-[0.25em] text-ink-muted max-w-3xl mx-auto mb-2">
        <span>Digital Edition</span>
        <span>{today}</span>
        <span>Rp 0,00 — Gratis</span>
      </div>
      <h1 className="font-headline text-4xl md:text-6xl font-black text-ink-black tracking-tight leading-none">
        The Daily Cyber Detective
      </h1>
      <p className="font-display text-xs md:text-sm text-ink-muted mt-2 italic tracking-wide">
        "Setiap tautan punya cerita. Kami menyelidikinya."
      </p>
    </header>
  );
}
