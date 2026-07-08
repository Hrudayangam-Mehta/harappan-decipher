import type { Config } from "tailwindcss";

const config: Config = {
  content: [
    "./app/**/*.{ts,tsx}",
    "./components/**/*.{ts,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        terracotta: {
          DEFAULT: "#8B3A2A",
          bright: "#C05A44",
          soft: "#D67E63",
        },
        parchment: {
          DEFAULT: "#F5EDD8",
          dim: "#D8CDB2",
          faint: "#A89F8C",
        },
        oxide: {
          DEFAULT: "#2A7B8C",
          bright: "#3D9DB2",
          soft: "#7FC4D2",
        },
        ink: {
          950: "#12100D",
          900: "#17150F",
          DEFAULT: "#1C1A17",
          800: "#232019",
          700: "#2B2820",
          600: "#3A352A",
          500: "#4C4637",
        },
      },
      fontFamily: {
        display: ["var(--font-display)", "Georgia", "serif"],
        body: ["var(--font-body)", "system-ui", "sans-serif"],
      },
      maxWidth: {
        content: "72rem",
      },
    },
  },
  plugins: [],
};

export default config;
