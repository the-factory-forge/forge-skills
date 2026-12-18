#!/bin/sh
# Write the distributable tree from a pinned Forge Template commit to stdout.
set -eu

if [ "$#" != 2 ]; then
  echo "Usage: sh export-forge-foundation.sh TEMPLATE_CHECKOUT REVISION > foundation.tar" >&2
  exit 2
fi

revision=$(git -C "$1" rev-parse --verify --end-of-options "$2^{commit}")
# Older pinned templates (including v0.0.4) still ship provider planning configuration.
exec git -C "$1" archive --format=tar "$revision" -- . \
  ':(top,exclude).sync-template' ':(top,exclude).agents/configs/.sync-template' \
  ':(top,exclude)docs/registry-sync.md' ':(top,exclude)docs/registry-sync' \
  ':(top,exclude)openspec' \
  ':(top,exclude).release' ':(top,exclude).agents/configs/.release' \
  ':(top,exclude).agents/.release.json' ':(top,exclude)docs/releases' \
  ':(top,exclude).mcp.json' ':(top,exclude).vscode/mcp.json' \
  ':(top,exclude)MECHANICS.md' ':(top,exclude)MECHANICS.template.md' \
  ':(glob,exclude)**/.env' ':(glob,exclude)**/.env*.local'
