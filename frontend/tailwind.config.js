/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      colors: {
        ink: "#102a2b",
        mint: "#dff4ed",
        teal: "#178276",
        coral: "#ee775f",
        sand: "#fbf8f1",
      },
      fontFamily: {
        sans: ["Manrope", "ui-sans-serif", "sans-serif"],
        display: ["DM Sans", "ui-sans-serif", "sans-serif"],
      },
      boxShadow: { panel: "0 16px 45px rgba(24, 72, 68, 0.08)" },
    },
  },
  plugins: [],
};
