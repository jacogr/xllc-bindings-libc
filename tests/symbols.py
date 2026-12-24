# Copyright (c) 2026 xllc contributors
# SPDX-License-Identifier: MIT OR Apache-2.0

"""Require a single bounded symbol lookup and visible tool failures."""

import os
from pathlib import Path
import runpy
import subprocess
import tempfile
import unittest
from unittest.mock import patch


symbols = runpy.run_path("tools/binding_abi.py")["undefined_symbols"]


class Symbols(unittest.TestCase):
	def test_timeout(self):
		"""Identify the object and pinned reader without retrying a stalled command."""
		with tempfile.TemporaryDirectory(dir="build") as directory:
			obj = Path(directory) / "probe with spaces.o"
			obj.write_bytes(b"fixture")
			with patch.dict(os.environ, LLVM_BIN="llvm tools"), patch("subprocess.check_output",
					side_effect=subprocess.TimeoutExpired("llvm-nm", 15)) as run:
				with self.assertRaisesRegex(RuntimeError, r"llvm-nm.*probe with spaces.o.*7 bytes"):
					symbols(obj)
				run.assert_called_once_with([Path("llvm tools/llvm-nm"), "-u", "-j", obj], text=True, timeout=15)

	def test_failure(self):
		"""An unsuccessful reader must never look like an empty symbol list."""
		with patch("subprocess.check_output", side_effect=subprocess.CalledProcessError(1, "llvm-nm")):
			with self.assertRaises(subprocess.CalledProcessError):
				symbols(Path("bad.o"))


if __name__ == "__main__":
	# Allow this focused check to run in a fresh checkout.
	Path("build").mkdir(exist_ok=True)
	unittest.main()
