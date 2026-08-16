/** @type {import('tailwindcss').Config} */
export default {
  darkMode: ["class"],
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      fontFamily: {
        sans: ["Inter", "-apple-system", "BlinkMacSystemFont", "sans-serif"],
        display: ["Manrope", "sans-serif"],
        mono: ["IBM Plex Mono", "ui-monospace", "monospace"],
      },
      colors: {
        ink: "#0f172a",
        teal: {
          DEFAULT: "#0e7490",
          deep: "#155e75",
          light: "#67e8f9",
        },
        surface: "#f3f5f8",
        violet: {
          DEFAULT: "#6d28d9",
          soft: "#ede9fe",
          deep: "#4c1d95",
        },
        amber: {
          DEFAULT: "#d97706",
          soft: "#fef3c7",
        },
        danger: "#dc2626",
        border: "#e2e8f0",
      },
      boxShadow: {
        card: "0 1px 2px rgba(15,23,42,0.04)",
        "card-hover": "0 10px 24px -10px rgba(15,23,42,0.18)",
        header: "0 10px 30px -8px rgba(15,23,42,0.35)",
      },
      keyframes: {
        pulseTravel: {
          "0%": { strokeDashoffset: "1000" },
          "100%": { strokeDashoffset: "0" },
        },
      },
      animation: {
        pulseTravel: "pulseTravel 3.2s linear infinite",
      },
    },
  },
  plugins: [],
};
