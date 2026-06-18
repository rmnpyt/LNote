import type { Config } from "tailwindcss";
const config: Config = {
  content: ["./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        ink: "#1c1b1a",
        paper: "#faf8f3",
        accent: "#3a5a40",
        accentSoft: "#a3b18a",
      },
      fontFamily: {
        serif: ["Georgia", "Cambria", "serif"],
        sans: ["ui-sans-serif", "system-ui", "sans-serif"],
      },
    },
  },
  plugins: [],
};
export default config;
