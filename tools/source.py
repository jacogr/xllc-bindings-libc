# Copyright (c) 2026 xllc contributors
# SPDX-License-Identifier: MIT OR Apache-2.0

"""Read guarded catalogue and LLVM ranges. Adapted from xllc 90db590 bootstrap/xllc.py."""

import platform
import re
import sys


_atom = re.compile(rb""";[^\n]*|\n|(?:[@%]|&[sz]?)?"[^"]*"|'[^']*'|~\w+|[./]\w+|&[A-Z][\w.]*::\w+|[@%&]?[-\w.$]+|\S""")
_pairs = {b"(": b")", b"[": b"]", b"<": b">", b"{": b"}"}
_selection = re.compile(rb'[@%](?:"[^"]*"|[-a-zA-Z_.$][-\w.$]*|[0-9]+)|&[A-Z]\w*(?:::[A-Z]\w*|(?:\.[A-Z]\w*)*)')
_stem = rb'(?:[A-Za-z0-9_-]+/)*[A-Za-z0-9_-]+'
_header = re.compile(_stem + rb'\.h')
_web_key = re.compile(_stem + rb'(?:\.h)?')
_binding = re.compile(rb'&binding[ \t]+([-\w.$]+)[ \t]+<([^>\r\n]+)>(?=[ \t\r]*(?:;|\n|$))')
PROFILES = (("darwin", "aarch64"), ("linux", "aarch64"), ("linux", "x86_64"))
_guard = re.compile(rb'&cfg[ \t]*\([ \t]*(os|arch)[ \t]*=[ \t]*"(\w+)"[ \t]*\)[ \t]*')


def units(source, start, end):
	"""Yield significant byte ranges at one depth, including physical newlines."""
	stack = []
	for match in _atom.finditer(source, start, end):
		# Only the outermost opener and matching closer belong to this depth.
		left, right = match.span()
		text = match[0]
		if text == b"&" and source[right:right + 1] in (b"~", b"%"):
			# Quoted text and comments are already complete scanner units.
			raise ValueError(f"removed address shorthand at byte {left}, use &addr(path)")
		if text.startswith(b";"):
			# Leave the newline visible for logical statement boundaries.
			continue
		if text in (b'"', b"'"):
			# An unmatched quote must not expose its contents as syntax.
			raise ValueError(f"unfinished quote at byte {left}")
		if text.startswith((b"'", b'&"', b'&s"', b'&z"')) and b"\n" in text:
			# Only ordinary LLVM quotes may span physical lines.
			raise ValueError(f"unfinished quote at byte {left}")
		if text in _pairs:
			# Retain each opener for matching and error locations.
			stack.append((text, left))
			continue
		if text in _pairs.values():
			# A closing delimiter belongs to the most recent opener only.
			if not stack or _pairs[stack[-1][0]] != text:
				# Stop before a mismatched closer can change the enclosing span.
				raise ValueError(f"unexpected delimiter at byte {left}")
			_, left = stack.pop()
		if not stack:
			# Collapse each balanced group into one opaque range.
			yield left, right
	if stack:
		# Never silently drop a partial group at the scan boundary.
		raise ValueError(f"unclosed delimiter at byte {stack[-1][1]}")


def boundaries(source, start, end, separator):
	"""Yield first and last units so the index can skip already balanced bodies."""
	first = None
	for left, right in units(source, start, end):
		# Inspect only the first byte so even a large body stays in the source.
		char = source[left:left + 1]
		if char == b"\n" and (separator != char or first is None or continued):
			# Lists span lines and unfinished statements survive blank/comment lines.
			continue
		if char == separator:
			# Only the final list comma can be followed by an empty element.
			if first is None:
				# A second separator would silently discard a missing operand.
				raise ValueError(f"empty element at byte {left}")
			yield first, last
			first = None
			continue
		if first is None:
			# Exclude leading trivia without changing offsets inside the item.
			first = slice(left, right)
		last = slice(left, right)
		continued = char in (b",", b"=")
	if first is not None:
		# EOF terminates the last statement even without a newline.
		yield first, last


def spans(source, start, end, separator=b"\n"):
	"""Trim outer trivia while retaining physical offsets within statements or lists."""
	for first, last in boundaries(source, start, end, separator):
		# Interior whitespace and comments still belong to this item.
		yield slice(first.start, last.stop)


def pieces(source, start, end):
	"""Keep just the top-level parts of one type, parameter or header."""
	parts = []
	for a, b in units(source, start, end):
		# Newlines inside a managed list are trivia, even after a comment.
		if source[a:a + 1] != b"\n":
			# Retain a slice so nested groups stay in the shared buffer.
			parts.append(slice(a, b))
	return parts


def ownership(source, item):
	"""Keep inspected ownership on its original declaration and fixed parameter slots."""
	consumes = {str(slot): arg["mode"] for slot, arg in enumerate(item["parameters"], 1)
		if arg["mode"].startswith("&owned")}
	contract = {}
	if item.get("owned"):
		# An outcome alone does not establish an ownership contract.
		contract.update({key: item[key] for key in ("owned", "failure_sentinel", "outcome") if key in item})
	if consumes:
		# The trailing ellipsis is not a parameter and has no ownership slot.
		contract["parameters"] = consumes
	if contract:
		# Preserve spelling and aliases without reconstructing a declaration from C.
		contract["declaration"] = source[slice(*item["range"])].decode()
	return contract


def decode_escape(match):
	"""Decode a doubled backslash or two hexadecimal digits into a single byte."""
	if match[1] == b"\\":
		# A literal backslash consumes both bytes of the escape.
		return b"\\"
	return bytes([int(match[1], 16)])


def decode_bytes(raw):
	"""Decode LLVM byte escapes without interpreting the result as Unicode."""
	return re.sub(rb"\\(\\|[0-9a-fA-F]{2})", decode_escape, raw)


def identifier(name):
	"""Resolve quoted LLVM names to the same simple identities as bare spellings."""
	if name.startswith(('@"', '%"')):
		# Keep non-identifier bytes and explicit linker prefixes in their LLVM form.
		raw = decode_bytes(name[2:-1].encode())
		if re.fullmatch(rb"[-a-zA-Z_.$][-\w.$]*", raw):
			return name[0] + raw.decode("ascii")
	return name


def parse_binding(line, path, start, offset=0):
	"""Validate the same marker grammar for a prefix probe and full source validation."""
	match = _binding.match(line, start)
	if not match or not (_web_key if match[1] == b"web" else _header).fullmatch(match[2]):
		# Include the original byte offset even when reading just one line.
		raise ValueError(f"{path}: invalid_binding at byte {offset + start}: use &binding c <name.h> or &binding web <web/dom>")
	if match[1] not in (b"c", b"web"):
		# An unknown ecosystem cannot silently select C.
		raise ValueError(f"{path}: unsupported_binding_ecosystem at byte {offset + start}: use c or web")
	return match[1], match[2], slice(offset + start, offset + match.end())


def binding_identity(source, path):
	"""Return (ecosystem, key, directive slice) or None for an unmarked file."""
	if b"&binding" not in source:
		# Ordinary modules need no metadata scan.
		return None
	first = True
	identity = None
	for token in _atom.finditer(source):
		# Ignore trivia and keep quoted tokens opaque even in inactive guards.
		if token[0] == b"\n" or token[0].startswith(b";"):
			continue
		# Match the exact directive, leaving longer words alone.
		if token[0] == b"&binding":
			# Only the first token of the physical file can introduce metadata.
			if not first:
				raise ValueError(f"{path}: misplaced_binding: misplaced or repeated &binding at byte {token.start()}")
			identity = parse_binding(source, path, token.start())
		first = False
	return identity


def function_alias(source, first, last, path, aliases):
	"""Record a managed global alias without confusing it with native LLVM storage."""
	parts = [source[part] for part in pieces(source, first.stop, last.stop)]
	if parts[:2] != [b"=", b"&alias"]:
		# Ordinary globals and native aliases have no managed mapping.
		return
	if len(parts) != 3 or not parts[2].startswith(b"@") or not _selection.fullmatch(parts[2]):
		# A catalogue alias names exactly one physical function.
		raise ValueError(f"{path}: invalid function alias at byte {first.start}")
	public = identifier(source[first].decode())[1:]
	physical = identifier(parts[2].decode())
	if aliases.setdefault(public, physical) != physical:
		# Repetition is harmless only for the same target.
		raise ValueError(f"{path}: conflicting function alias for {public!r}")


def native_profile():
	"""Map the running machine to the compiler's architecture spelling."""
	machine = platform.machine()
	profile = sys.platform, "aarch64" if machine == "arm64" else machine
	if profile not in PROFILES:
		# Never infer a different platform from an unsupported machine.
		raise ValueError(f"unsupported libc host: {profile}")
	return profile


def selected_ranges(source, path, profile, start=0, end=None, depth=0):
	"""Yield original module ranges, retaining active omission comments."""
	if profile not in PROFILES:
		# The catalogue covers only the three native SDK and glibc profiles.
		raise ValueError(f"{path}: unsupported libc profile {profile}")
	if end is None:
		# The initial call covers the complete physical source.
		end = len(source)
	cursor = start
	for first, last in boundaries(source, start, end, b"\n"):
		# Inline includes retain their separate path validation in the loader.
		if source[first] != b"&cfg":
			# Ordinary statements remain part of the current contiguous range.
			continue
		match = _guard.match(source, first.start, last.stop)
		if not match:
			# Reject unsupported guard syntax in reachable ranges.
			raise ValueError(f"{path}: invalid include guard at byte {first.start}")
		index = 0 if match[1] == b"os" else 1
		value = match[2].decode()
		if not any(value == target[index] for target in PROFILES):
			# A misspelling must not silently suppress a declaration or skip.
			raise ValueError(f"{path}: invalid include guard at byte {first.start}")
		if source.startswith(b"&include", match.end()):
			# Preserve the complete inline directive, including its selector.
			continue
		if match.end() != last.start or source[last.start] != ord("{"):
			# Exactly one balanced block must follow the selector.
			raise ValueError(f"{path}: invalid include guard at byte {first.start}")
		if depth >= 64:
			# Bound recursive selection independently of the iterative delimiter stack.
			raise ValueError(f"{path}: guard nesting limit at byte {first.start}")
		yield cursor, first.start
		if value == profile[index]:
			# The outer scan already balanced even the bytes we skip.
			yield from selected_ranges(source, path, profile, last.start + 1, last.stop - 1, depth + 1)
		cursor = last.stop
	yield cursor, end
