<!--
Copyright (c) 2026 xllc contributors
SPDX-License-Identifier: MIT OR Apache-2.0
-->

# Repository workflow

- Use `master` as the default branch and the base for pull requests.
- Use Conventional Commits for every commit subject and pull request title. Use `type: description` or `type(scope): description`, for example `docs: define repository workflow`.
- After the initial commit, make all changes on a separate branch and submit them through a pull request. Never push directly to `master`.
- Work only in your assigned folders. Use the assigned checkout as your working repository; do not substitute a temporary checkout or an unassigned worktree. Keep build output, scratch files, logs, and current delivery records in that checkout's `build/` directory.

## Copyright headers

- Start xllc source and fixtures with a copyright header
  `; Copyright (c) 2026 xllc contributors` and
  `; SPDX-License-Identifier: MIT OR Apache-2.0`, in that order.
- Start other checked-in files with the same notices in their own comment syntax.
- Keep a shebang on the first line when present. Preserve the archived license texts verbatim.

## Catalogue verification

- Keep the header reference and coverage records in sync with changes to the bindings.
- Run `make test` with `XLLC` and `LLVM_BIN` set as described in the README. Check host-specific changes on the supported CI platforms.
- Use the [native probe guide](docs/libc-coverage.md#adding-a-native-probe) for additions. Keep the independent coverage checks and avoid copying routine signatures into Python.
- Comment new or changed functions and branches. Keep suggestions separate from reviewed declarations.
