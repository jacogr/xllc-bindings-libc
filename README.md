<!--
Copyright (c) 2026 xllc contributors
SPDX-License-Identifier: MIT OR Apache-2.0
-->

# xllc-bindings-libc

> The C and POSIX bindings have moved to [jacogr/xllc-bindings](https://github.com/jacogr/xllc-bindings/blob/master/docs/libc/README.md).
> Use that repository for new work and issue reports. The instructions below apply to existing checkouts of this repository.

This catalogue exposes 32 C and POSIX headers to [xllc](https://github.com/jacogr/xllc).
See the [header reference](docs/bindings.md) and [coverage records](docs/libc-coverage.md)
for supported functions, constants and host differences.

## Use the catalogue

Set `XLLC` to an xllc executable and `LLVM_BIN` to the matching LLVM tools directory.
Save this example as `build/hello.xlls` after creating the `build` directory.

```llvm
&import <stdio.h> { @puts }
define i32 @main() {
  @puts(&z"Hello")
  &ret 0
}
```

Pass the `bindings` directory to `-I`. Each filename mirrors the logical header,
including the `.h` and any subdirectories. For example, `<stdio.h>` uses
[`stdio.h.xlls`](bindings/stdio.h.xlls) and `<sys/stat.h>` uses
[`sys/stat.h.xlls`](bindings/sys/stat.h.xlls). Use nightly `0.0.261226.1146-a27e60c`
or later so the compiler resolves headers from these paths alone.

From this checkout, build the example and link against the host libc.

```sh
"$XLLC" build build/hello.xlls -I "$PWD/bindings" -o build/hello.bc
"$LLVM_BIN/clang" build/hello.bc -o build/hello
build/hello
```

On macOS, supply `-isysroot "$(xcrun --show-sdk-path)"` to Clang if it needs the SDK path.
From another project, pass the absolute path to this repository's `bindings` directory.

## Verify the catalogue

Run `make test` with Python 3, Make, the host C headers, Clang, llvm-nm and xllc.
The [workflow](.github/workflows/ci.yml) reads the [latest verified xllc version](https://github.com/jacogr/xllc/releases/download/nightly/version.txt)
once per run. Darwin arm64 (LLVM 22) and glibc Linux arm64 and x86-64 (LLVM 21)
verify the archive checksum and compiler version before testing this checkout.
To reproduce a run, use the version logged by the selection job and the
[matching release](https://github.com/jacogr/xllc/releases).

Run `make abi` for native checks, `make audit` for two byte-identical string.h reports,
`make suggest` to review [suggestions](docs/binding-suggestions.md) for this host,
or `make measure` for the five sample inventories. See the [migration record](docs/migration.md)
for source history, verification against the original snapshot and test ownership.

## License

Choose either [MIT](LICENSE-MIT) or [Apache-2.0](LICENSE-APACHE).
