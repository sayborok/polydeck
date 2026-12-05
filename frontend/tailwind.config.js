/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  theme: {
    extend: {
      fontFamily: {
        sans: ["Inter", "system-ui", "-apple-system", "sans-serif"],
        mono: ["JetBrains Mono", "Consolas", "monospace"],
      },
      colors: {
        canvas: "#0e0e10",
        panel: "#141417",
        elevated: "#1b1b1f",
        border: "#27272c",
        accent: "#e57c3a",
      },
    },
  },
  plugins: [],
};
