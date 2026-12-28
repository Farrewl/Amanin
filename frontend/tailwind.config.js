/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      colors: {
        "vintage-paper": "#f4ecd8",
        "vintage-paper-dark": "#e8dcbe",
        "ink-black": "#1a1815",
        "ink-muted": "#4a453e",
        "stamp-safe": "#2e6f40",
        "stamp-warning": "#c98a2c",
        "stamp-danger": "#a82828",
      },
      fontFamily: {
        headline: ["'Playfair Display'", "serif"],
        display: ["Cinzel", "serif"],
        mono: ["'JetBrains Mono'", "monospace"],
      },
      keyframes: {
        stampHit: {
          "0%": { transform: "scale(3) rotate(-12deg)", opacity: "0" },
          "55%": { transform: "scale(0.9) rotate(-12deg)", opacity: "1" },
          "75%": { transform: "scale(1.08) rotate(-12deg)" },
          "100%": { transform: "scale(1) rotate(-12deg)", opacity: "1" },
        },
        sirenPulse: {
          "0%, 100%": { boxShadow: "0 0 0 0 rgba(168,40,40,0.0)" },
          "50%": { boxShadow: "0 0 0 12px rgba(168,40,40,0.12)" },
        },
        floatSlow: {
          "0%, 100%": { transform: "translateY(0px)" },
          "50%": { transform: "translateY(-6px)" },
        },
      },
      animation: {
        stamp: "stampHit 0.5s cubic-bezier(0.34, 1.56, 0.64, 1) forwards",
        siren: "sirenPulse 1s ease-in-out infinite",
        float: "floatSlow 3s ease-in-out infinite",
      },
    },
  },
  plugins: [],
};
