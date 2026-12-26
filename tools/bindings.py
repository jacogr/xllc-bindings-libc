# Copyright (c) 2026 xllc contributors
# SPDX-License-Identifier: MIT OR Apache-2.0

"""Enumerate maintained headers for ABI checks and source audits."""

import os
from pathlib import Path
import runpy


ROOT = Path(__file__).resolve().parents[1]
SOURCE = runpy.run_path(str(ROOT / "tools/source.py"))
XLLC = os.environ.get("XLLC", "xllc")


def selected_headers():
	"""Use the maintained catalogue independent of the caller's working directory."""
	return inventory(ROOT / "bindings")


def inventory(root):
	"""Use each relative filename without its final .xlls suffix as the C header."""
	headers = {}
	seen = {}
	for source in sorted(root.rglob("*.xlls")):
		# A directory or an unreachable filename cannot supply a maintained header.
		key = source.relative_to(root).with_suffix("").as_posix()
		if not source.is_file() or not SOURCE["_header"].fullmatch(key.encode()):
			raise ValueError(f"invalid binding path: {source}")
		folded = key.casefold()
		if folded in seen:
			# Keep the catalogue portable to case-insensitive filesystems.
			raise ValueError(f"binding collision for {key}: {seen[folded]} and {source}")
		seen[folded] = source
		headers[key] = source
	if not headers:
		# A missing source tree must never yield an empty inventory.
		raise ValueError(f"no bindings under {root}")
	return dict(sorted(headers.items()))
