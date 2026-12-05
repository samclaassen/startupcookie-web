// Tailwind build config for startupcookie.com.
// The theme below is copied exactly from the inline `tailwind.config` that every page
// used with the Play CDN (cdn.tailwindcss.com, which served Tailwind 3.4.17).
// Rebuild /assets/tailwind.css after adding or changing classes: see scripts/build-css.sh.
module.exports = {
  content: [
    './**/*.html',
    './script.js',
    './site-config.js',
    '!./node_modules/**',
    '!./dist/**',
  ],
  // Classes that only exist at runtime: the YouTube iframe injected by the homepage
  // video's onclick handler, and the `hidden` class script.js removes.
  safelist: ['w-full', 'h-full', 'absolute', 'inset-0', 'hidden'],
  theme: {
    extend: {
      fontFamily: {
        lustria: ['Lustria', 'serif'],
        sans: ['ui-sans-serif', 'system-ui', 'sans-serif']
      },
      colors: {
        'green-highlight': 'transparent',
        'blue-link': '#4f69eb',
        'border-gray': '#dcdcdc',
      },
    }
  }
};
