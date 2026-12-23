# Copyright (c) 2026 xllc contributors
# SPDX-License-Identifier: MIT OR Apache-2.0

"""Compare the extraction with the reviewed compiler commit, including the licenses."""

from pathlib import Path
import subprocess
import sys

from bindings import ROOT, SOURCE, selected_headers


REVISION = "90db590a8dc4c9e4901aefcc2077b3e47feba2b3"


def compare(checkout):
	"""Check both logical identities and exact path contents directly against Git."""
	def git(*args):
		"""Use the named checkout without relying on its current branch or files."""
		return subprocess.check_output(["git", "-C", checkout, *args])

	files = git("ls-tree", "-r", "--name-only", "-z", REVISION, "--", "bindings").decode().split("\0")[:-1]
	expected = set(files)
	actual = {p.relative_to(ROOT).as_posix() for p in (ROOT / "bindings").rglob("*") if p.is_file()}
	if actual != expected:
		# Include unexpected files even when registration would ignore them.
		raise ValueError(f"catalogue path mismatch: {sorted(actual ^ expected)}")
	headers = selected_headers()
	for name in [*files, "LICENSE-APACHE", "LICENSE-MIT"]:
		original = git("show", f"{REVISION}:{name}")
		target = ROOT / name
		if target.is_symlink() or target.read_bytes() != original:
			# Consumer offsets and license texts require byte identity.
			raise ValueError(f"changed file: {name}")
		if name in expected:
			# Recover keys from the reviewed bytes independently of the destination path.
			ecosystem, key, _ = SOURCE["binding_identity"](original, name)
			if ecosystem != b"c" or headers.get(key.decode()) != target:
				raise ValueError(f"changed marker: {name}")
	print(f"Matched {len(headers)} keys, {len(files)} source files and both licenses at {REVISION}")


if __name__ == "__main__":
	# This historical check is separate from ongoing changes to the library.
	if len(sys.argv) != 2 or not sys.argv[1]:
		sys.exit("usage: make compare XLLC_SOURCE=/path/to/xllc")
	compare(Path(sys.argv[1]))
