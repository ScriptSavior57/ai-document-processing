#!/bin/sh
set -e

echo "Current directory: $(pwd)"
echo "Files in current directory:"
ls -la

# Add local binaries to PATH for pnpm and other tools
export PATH=/app/node_modules/.bin:/app/.next/standalone/node_modules/.bin:$PATH

echo "PATH is now: $PATH"

if [ $# -gt 0 ]; then
  # If there are arguments passed, run them as a command
  exec "$@"
else
  # Otherwise, start the Next.js server by default
  echo "Starting Next.js standalone server in foreground for debugging..."
  export PORT=3000
  exec node /app/server.js
fi

echo "Next.js server exited. If it started correctly, this is unexpected for foreground mode."
exit 1
