/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        'brand-blue': '#003478',
        'electric-blue': '#00B0FF',
      },
    },
  },
  plugins: [],
}

// Made with Bob
