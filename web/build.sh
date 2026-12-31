#!/bin/bash
cd "$(dirname "$0")"; node tojson.mjs; node solid.mjs; npx esbuild src/main.js --bundle --format=esm --minify --target=es2022 --outfile=public/app.js --loader:.png=empty --loader:.jpg=empty --loader:.json=json --legal-comments=none "$@" 2>&1 | tail -20
