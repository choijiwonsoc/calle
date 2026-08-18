import type { Config } from "tailwindcss";

export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        bg: "#14181C",
        panel: "#1C2229",
        panelBorder: "#2A323B",
        ink: "#EDEAE1",
        inkMuted: "#8B94A0",
        amber: "#E8A33D",
        cyan: "#4FB8C4",
        green: "#7CB88F",
        red: "#D96C6C",
      },
      fontFamily: {
        display: ["Space Grotesk", "sans-serif"],
        body: ["IBM Plex Sans", "sans-serif"],
        mono: ["IBM Plex Mono", "monospace"],
      },
      keyframes: {
        pulse_light: {
          "0%, 100%": { opacity: "1" },
          "50%": { opacity: "0.35" },
        },
      },
      animation: {
        pulse_light: "pulse_light 1.4s ease-in-out infinite",
      },
    },
  },
  plugins: [],
} satisfies Config;
