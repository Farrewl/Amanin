export default function Footer() {
  return (
    <footer className="mt-12 py-6 text-center border-t-2 border-ink-black/15">
      <p className="font-mono text-[11px] text-ink-muted px-4">
        Cyber Detective Hub &copy; {new Date().getFullYear()} — ditenagai model ML buatan sendiri.
        <br className="md:hidden" /> Bukan pengganti tinjauan keamanan profesional.
      </p>
    </footer>
  );
}
