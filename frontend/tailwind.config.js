/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      // Renkler buzdolabından: emaye kapak, cam raf, iç lamba.
      colors: {
        ice: "#E6EFED",
        enamel: "#FBFDFC",
        glass: "#BDD5D1",
        ink: { DEFAULT: "#14302B", soft: "#4A6660" },
        tomato: { DEFAULT: "#D2361D", dark: "#AE2A14", light: "#FCE9E5" },
        herb: { DEFAULT: "#1C7348", light: "#DDF0E5" },
        lamp: { DEFAULT: "#FFC94A", light: "#FFF3CF", dark: "#7A5200" },
      },
      fontFamily: {
        display: ['"Gabarito Variable"', "system-ui", "sans-serif"],
        sans: ['"Onest Variable"', "system-ui", "sans-serif"],
      },
    },
  },
  plugins: [],
};
