/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  darkMode: 'class',
  theme: {
    extend: {
      colors: {
        obsidian: {
          950: '#0b0c0e',
          900: '#101114',
          850: '#15161a',
          800: '#1a1c22',
          750: '#21242b',
          700: '#2a2d36',
          border: 'rgba(255, 255, 255, 0.08)',
          borderSubtle: 'rgba(255, 255, 255, 0.04)',
          borderHover: 'rgba(255, 255, 255, 0.16)'
        },
        alabaster: {
          50: '#fbfbf9',
          100: '#f6f5f1',
          200: '#edebe4',
          300: '#ded9cc',
          400: '#c5bfb0',
          border: '#ded9cc',
          borderSubtle: '#eae6dd',
          borderHover: '#b5ae9f'
        },
        petrol: {
          900: '#062d2a',
          800: '#0c4642',
          700: '#0f5e59',
          600: '#0f766e',
          500: '#14b8a6',
          400: '#2dd4bf',
          100: '#ccfbf1',
          50: '#f0fdfa'
        },
        crimson: {
          900: '#4c0519',
          800: '#881337',
          700: '#9f1239',
          600: '#be123c',
          500: '#e11d48',
          100: '#ffe4e6',
          50: '#fff1f2'
        },
        sage: {
          900: '#064e3b',
          800: '#065f46',
          700: '#047857',
          600: '#059669',
          500: '#10b981',
          100: '#d1fae5',
          50: '#ecfdf5'
        },
        amberwarm: {
          900: '#78350f',
          800: '#92400e',
          700: '#b45309',
          600: '#d97706',
          500: '#f59e0b',
          100: '#fef3c7',
          50: '#fffbeb'
        }
      },
      fontFamily: {
        sans: ['Inter', 'system-ui', '-apple-system', 'BlinkMacSystemFont', 'Segoe UI', 'Roboto', 'sans-serif'],
        mono: ['JetBrains Mono', 'ui-monospace', 'SFMono-Regular', 'Menlo', 'Monaco', 'Consolas', 'monospace']
      },
      boxShadow: {
        'micro': '0 1px 2px 0 rgba(0, 0, 0, 0.05)',
        'panel': '0 1px 3px 0 rgba(0, 0, 0, 0.1), 0 1px 2px -1px rgba(0, 0, 0, 0.1)',
        'elevated': '0 4px 12px -2px rgba(0, 0, 0, 0.12), 0 2px 6px -2px rgba(0, 0, 0, 0.08)',
        'inset-hairline': 'inset 0 1px 0 0 rgba(255, 255, 255, 0.05)'
      }
    },
  },
  plugins: [],
}
