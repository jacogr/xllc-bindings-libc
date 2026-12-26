# Copyright (c) 2026 xllc contributors
# SPDX-License-Identifier: MIT OR Apache-2.0

"""Exercise catalogue additions through the same native checks as make abi."""

from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch

import libc_tests


class RoutineProbes(unittest.TestCase):
	def setUp(self):
		"""Give each mutation an isolated catalogue and leave maintained sources intact."""
		temp = tempfile.TemporaryDirectory(dir="build")
		self.addCleanup(temp.cleanup)
		self.root = Path(temp.name).resolve() / "bindings"
		shutil.copytree(libc_tests.directory, self.root)
		self.header = self.root / "sched.h.xlls"
		shutil.copyfile("tests/fixtures/sched.h.xlls", self.header)
		scope = patch.object(libc_tests, "directory", self.root)
		scope.start()
		self.addCleanup(scope.stop)

	def test_nested_key(self):
		"""Even an empty source gets its logical name from its relative path."""
		source = self.root / "sys" / "sample.h.xlls"
		source.touch()
		headers = libc_tests.catalogue["inventory"](self.root)
		self.assertEqual(headers["sys/sample.h"], source)

	def test_missing_header_suffix(self):
		"""A legacy filename cannot obtain its missing .h from a marker."""
		self.header.rename(self.root / "sched.xlls")
		with self.assertRaisesRegex(ValueError, "invalid binding path"):
			libc_tests.catalogue["inventory"](self.root)

	def test_new_header(self):
		"""Discover, compile and link a new function, constant and reasoned omission."""
		libc_tests.native_c_bindings()

	def test_incompatible(self):
		"""A linkable symbol with a different result width must fail the Clang comparison."""
		self.header.write_text(self.header.read_text().replace("i32 @sched_yield", "i64 @sched_yield"))
		with self.assertRaisesRegex(SystemExit, r"sched\.h sched_yield expected .*i32\(\).*got .*i64\(\)"):
			libc_tests.native_c_bindings()

	def test_incorrect_constant(self):
		"""Ask Clang to reject a new macro value outside the committed baseline."""
		path = self.root / "stdio.h.xlls"
		path.write_text(path.read_text() + "\n&const SEEK_CUR = 7\n")
		with self.assertRaisesRegex(SystemExit, r"(?s)stdio\.h integer probe failed.*static assertion failed.*SEEK_CUR"):
			libc_tests.native_c_bindings()

	def test_omission(self):
		"""An unreasoned skip cannot extend the catalogue."""
		self.header.write_text(self.header.read_text() + "; @skip sched_get_priority_max\n")
		with self.assertRaisesRegex(SystemExit, "invalid sched.h omission"):
			libc_tests.native_c_bindings()

	def test_missing_omission(self):
		"""Keep the existing deferrals mandatory when new reasons are added."""
		path = self.root / "errno.h.xlls"
		path.write_text(path.read_text().replace("; @skip errno ", "; @skip other "))
		with self.assertRaisesRegex(SystemExit, r"missing omissions .*errno"):
			libc_tests.native_c_bindings()

	def test_missing_function(self):
		"""A different valid name cannot compensate for a lost public declaration."""
		path = self.root / "stdio.h.xlls"
		path.write_text(path.read_text().replace("@dprintf(", "@other("))
		with self.assertRaisesRegex(SystemExit, r"missing stdio\.h .*dprintf"):
			libc_tests.native_c_bindings()

	def test_missing_constant(self):
		"""Preserve the reviewed constant set independently of its size."""
		path = self.root / "limits.h.xlls"
		path.write_text(path.read_text().replace("&const INT_MIN ", "&const OTHER_MIN "))
		with self.assertRaisesRegex(SystemExit, r"limits\.h .*missing constants .*INT_MIN"):
			libc_tests.native_c_bindings()


if __name__ == "__main__":
	# Support focused runs before the first native build.
	Path("build").mkdir(exist_ok=True)
	unittest.main()
