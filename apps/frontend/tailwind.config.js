import {heroui} from "@heroui/theme"

/** @type {import('tailwindcss').Config} */
const config = {
  content: [
    './src/components/**/*.{js,ts,jsx,tsx,mdx}',
    './src/app/**/*.{js,ts,jsx,tsx,mdx}',
    "./node_modules/@heroui/theme/dist/**/*.{js,ts,jsx,tsx}"
  ],
  theme: {
    extend: {
      fontFamily: {
        sans: ["var(--font-sans)"],
        mono: ["var(--font-mono)"],
      },
      keyframes: {
        "fade-in": {
          "0%": { opacity: "0" },
          "100%": { opacity: "1" },
        },
        "slide-up": {
          "0%": { transform: "translateY(20px)", opacity: "0" },
          "100%": { transform: "translateY(0)", opacity: "1" },
        },
        "slide-down": {
          "0%": { transform: "translateY(-20px)", opacity: "0" },
          "100%": { transform: "translateY(0)", opacity: "1" },
        },
        "scale-in": {
          "0%": { transform: "scale(0.95)", opacity: "0" },
          "100%": { transform: "scale(1)", opacity: "1" },
        },
      },
      animation: {
        "fade-in": "fade-in 0.5s ease-out",
        "slide-up": "slide-up 0.5s ease-out",
        "slide-down": "slide-down 0.5s ease-out",
        "scale-in": "scale-in 0.4s ease-out",
        "fade-in-slow": "fade-in 0.8s ease-out",
        "slide-up-slow": "slide-up 0.8s ease-out",
      },
      colors: {
        // Main Colors
        main: {
          primary: '#1E80CC',
          secondary: '#1C64B2',
          disabled: '#E1F1FB',
        },
        // Sub Colors
        danger: '#FF3B30',
        'danger-secondary': '#FFECE9',
        border: '#E4E7EC',
        background: '#F2F2F2',
        'background-dark': '#828282',
        'background-secondary': '#F2F2F7',
        'background-white': '#FFFFFF',
        'background-white-secondary': '#F6F7F8',
        // Text Colors
        text: {
          black: '#1E1E1E',
          grey: '#828282',
          link: '#0071C1',
          disabled: '#B7BDC1',
          white: '#FFFFFF',
        },
      },
      // Custom Typography
      fontSize: {
        // Headings
        'heading-h1': ['32px', { lineHeight: '40px', fontWeight: '700' }],
        'heading-h2': ['28px', { lineHeight: '36px', fontWeight: '700' }],
        'heading-h3': ['24px', { lineHeight: '32px', fontWeight: '700' }],
        'heading-h4': ['20px', { lineHeight: '28px', fontWeight: '700' }],
        'heading-h5': ['18px', { lineHeight: '24px', fontWeight: '700' }],
        
        // Body Text
        'body-m': ['16px', { lineHeight: '24px', fontWeight: '400' }],
        'body-m-bold': ['16px', { lineHeight: '24px', fontWeight: '700' }],
        'body-s': ['14px', { lineHeight: '20px', fontWeight: '400' }],
        'body-s-bold': ['14px', { lineHeight: '20px', fontWeight: '700' }],
        
        // Button Text
        'button-m': ['16px', { lineHeight: '21px', fontWeight: '400' }],
        'button-m-bold': ['16px', { lineHeight: '21px', fontWeight: '700' }],
        'button-s': ['14px', { lineHeight: '20px', fontWeight: '400' }],
        'button-s-bold': ['14px', { lineHeight: '20px', fontWeight: '700' }],
      },
    },
  },
  darkMode: "class",
  plugins: [
    heroui({
      themes: {
        light: {
          colors: {
            background: "#FFFFFF",
            foreground: "#1E1E1E",
            primary: {
              50: "#E1F1FB",
              100: "#E1F1FB",
              200: "#B3D9F7",
              300: "#85C1F3",
              400: "#57A9EF",
              500: "#1E80CC",
              600: "#1C64B2",
              700: "#185299",
              800: "#144080",
              900: "#102E66",
              DEFAULT: "#1E80CC",
              foreground: "#FFFFFF",
            },
            secondary: {
              DEFAULT: "#1C64B2",
              foreground: "#FFFFFF",
            },
            danger: {
              DEFAULT: "#FF3B30",
              foreground: "#FFFFFF",
            },
            focus: "#1E80CC",
          },
        },
      },
    }),
    // Custom Typography Plugin
    function({ addUtilities }) {
      const newUtilities = {
        // Heading Styles
        '.text-heading-h1': {
          fontSize: '32px',
          lineHeight: '40px',
          fontWeight: '700',
        },
        '.text-heading-h2': {
          fontSize: '28px',
          lineHeight: '36px',
          fontWeight: '700',
        },
        '.text-heading-h3': {
          fontSize: '24px',
          lineHeight: '32px',
          fontWeight: '700',
        },
        '.text-heading-h4': {
          fontSize: '20px',
          lineHeight: '28px',
          fontWeight: '700',
        },
        '.text-heading-h5': {
          fontSize: '18px',
          lineHeight: '24px',
          fontWeight: '700',
        },
        
        // Body Text Styles
        '.text-body-m': {
          fontSize: '16px',
          lineHeight: '24px',
          fontWeight: '400',
        },
        '.text-body-m-bold': {
          fontSize: '16px',
          lineHeight: '24px',
          fontWeight: '700',
        },
        '.text-body-m-underline': {
          fontSize: '16px',
          lineHeight: '24px',
          fontWeight: '400',
          textDecoration: 'underline',
        },
        '.text-body-s': {
          fontSize: '14px',
          lineHeight: '20px',
          fontWeight: '400',
        },
        '.text-body-s-bold': {
          fontSize: '14px',
          lineHeight: '20px',
          fontWeight: '700',
        },
        '.text-body-s-underline': {
          fontSize: '14px',
          lineHeight: '20px',
          fontWeight: '400',
          textDecoration: 'underline',
        },
        
        // Button Text Styles
        '.text-button-m': {
          fontSize: '16px',
          lineHeight: '21px',
          fontWeight: '400',
        },
        '.text-button-m-bold': {
          fontSize: '16px',
          lineHeight: '21px',
          fontWeight: '700',
        },
        '.text-button-s': {
          fontSize: '14px',
          lineHeight: '20px',
          fontWeight: '400',
        },
        '.text-button-s-bold': {
          fontSize: '14px',
          lineHeight: '20px',
          fontWeight: '700',
        },
      }
      
      addUtilities(newUtilities)
    }
  ],
}

module.exports = config;