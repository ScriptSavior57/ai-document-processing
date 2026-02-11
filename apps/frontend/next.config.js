/** @type {import('next').NextConfig} */
const nextConfig = {
  eslint: {
    ignoreDuringBuilds: true,
  },
  output: 'standalone',
  // Ensure client-side navigation is enabled
  trailingSlash: false,
  // Disable static optimization for dynamic routes if needed
  experimental: {
    optimizeCss: false,
  },
};

module.exports = nextConfig;
