<!--
Copyright (c) 2026 xllc contributors
SPDX-License-Identifier: MIT OR Apache-2.0
-->

# Catalogue provenance and test ownership

The initial import preserves the 32 marked C headers from
[xllc 90db590](https://github.com/jacogr/xllc/tree/90db590a8dc4c9e4901aefcc2077b3e47feba2b3/bindings).
The [original commit history](https://github.com/jacogr/xllc/commits/90db590a8dc4c9e4901aefcc2077b3e47feba2b3/bindings/)
records authorship and review. The original Git tree under `bindings/` was
`b277dd07b3c71340521e16de1f98970ddd66638b`. Both repositories carry the same MIT and Apache-2.0 license texts.

At the import revision, run `make compare XLLC_SOURCE=/path/to/xllc` with a compiler
checkout containing that commit. This compares the complete path set, logical keys,
source bytes and both licenses against Git objects. Later catalogue changes can diverge
from this historical snapshot. Regular verification needs only the compiler executable.

The current catalogue appends `.xlls` to the complete header path. For example,
the original `bindings/sys/stat.xlls` is now `bindings/sys/stat.h.xlls`.
Directory consumers keep `&import <sys/stat.h>` unchanged. The snapshot
comparison translates the old filenames and still requires exact source bytes.
The audit derives keys by stripping only the final `.xlls`. The current compiler
still reads the matching markers. The native checks import every path-derived
key through one directory and compare the declarations against host C probes.

## Test migration

| Original at 90db590 | Independent check |
|---|---|
| `tests/libc_tests.py` group `native_c_bindings` with SDK and ABI helpers from `tests/binding_tests.py` and report helpers from `tests/runner/operations.py` and `tests/runner_support.py` | `make abi` runs [libc_tests.py](../tests/libc_tests.py) with explicit registration, source checks, C and LLVM ABI probes, host guards, negative cases and linked consumers. |
| `tests/native/c_bindings.xlls` and `tests/native/mach_time.xlls` | Both [fixtures](../tests/native) retain their original bytes. The Mach consumer runs on Darwin. |
| `tests/bindings_audit.py` | `make test` runs all 22 cases, covering 12 type recovery checks, two callback suggestion checks and eight other suggestion checks. |
| Compiler CI repeat audit | `make audit` compares two complete string.h reports on each host. |
| `tools/bindings-audit.py` and `tools/measure_bindings.py` | `make suggest` generates a draft and exercises comparison with a single host. Missing targets are expected in that comparison. `make measure` covers the five frozen samples. See [cross-host comparison](binding-suggestions.md). |
| `tools/binding_abi.py`, inventory and bootstrap scanner | The shared ABI checks use [bindings.py](../tools/bindings.py) and [source.py](../tools/source.py) for local inventory and guarded source parsing. Compiler checks use the configured executable. |

The compiler retains tests of registration, metadata, import resolution, packaging,
installation and the process wrapper. Its `native_callback_pilot` checks a synthetic
callback library and still needs the shared ABI helper for qsort and bsearch.
Those tests remain compiler responsibilities when the duplicate catalogue is retired.

## Object symbol checks

The [Linux x86-64 run](https://github.com/jacogr/xllc/actions/runs/51459208228/job/159019951528)
timed out reading undefined names from `probe.o`. The [same revision passed on rerun](https://github.com/jacogr/xllc/actions/runs/51459208228/job/159022963924).
The logs do not establish why the reader stalled. The migrated probes select
`llvm-nm -u -j` from the same LLVM directory as Clang to read names directly on
Mach-O and ELF. A timeout after 15 seconds reports the reader, object and size.
[Two tests](../tests/symbols.py) check that timeouts and reader errors fail the check
without retrying.
