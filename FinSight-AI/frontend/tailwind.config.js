/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  theme: {
    extend: {
      colors: {
        navy: { 950: '#08111f', 900: '#0b1730', 800: '#122247', 700: '#19305f' },
        emerald: { accent: '#2fbf9b' }
      },
      boxShadow: { panel: '0 1px 2px rgba(8,17,31,0.06), 0 8px 24px rgba(8,17,31,0.06)' }
    },
  },
  plugins: [],
}
