/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  darkMode: 'class',
  theme: {
    extend: {
      colors: {
        primary: '#1677ff',
        'tech-blue': '#0d1b2a',
        'tech-dark': '#1b2838',
        'tech-card': '#1e2d3d',
      },
    },
  },
  plugins: [],
  corePlugins: {
    preflight: false,  // 与 Ant Design 兼容
  },
};
