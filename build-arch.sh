#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-or-later
# Compatibility entry point for the native Arch package builder.
set -euo pipefail
exec "$(dirname -- "${BASH_SOURCE[0]}")/build.sh" arch "$@"
