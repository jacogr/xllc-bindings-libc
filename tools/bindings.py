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
	"""Index declared C identities, then verify maintained path conventions."""
	headers = {}
	seen = {}
	for source in sorted(root.rglob("*.xlls")):
		# A directory or an unreachable filename cannot supply a maintained header.
		path_key = source.relative_to(root).with_suffix(".h").as_posix()
		if not source.is_file() or not SOURCE["_header"].fullmatch(path_key.encode()):
			raise ValueError(f"invalid binding path: {source}")
		identity = SOURCE["binding_identity"](source.read_bytes(), source)
		if identity is None or identity[0] != b"c":
			# Every maintained source must declare its identity.
			raise ValueError(f"{source}: expected &binding c declaration")
		key = identity[1].decode("ascii")
		folded = key.casefold()
		if folded in seen:
			# Diagnose both providers even when one path also disagrees with its key.
			raise ValueError(f"binding collision for {key}: {seen[folded]} and {source}")
		seen[folded] = source
		headers[key] = source
	if not headers:
		# A missing source tree must never yield an empty inventory.
		raise ValueError(f"no bindings under {root}")
	for key, source in headers.items():
		# The maintained catalogue follows a stricter layout than external registrations.
		expected = source.relative_to(root).with_suffix(".h").as_posix()
		if key != expected:
			raise ValueError(f"{source}: declared <{key}>, expected <{expected}>")
	return dict(sorted(headers.items()))
