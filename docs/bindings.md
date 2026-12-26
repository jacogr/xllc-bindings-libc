<!--
Copyright (c) 2026 xllc contributors
SPDX-License-Identifier: MIT OR Apache-2.0
-->

# Libc bindings

## Installed libc bindings

The [maintained disk bindings](../bindings) cover the compiler's libc and POSIX dependencies plus the original disk functions. Each header has one self-contained source. The compiler resolves `<sys/stat.h>` as `sys/stat.h.xlls` relative to the bindings directory. The bootstrap and native compiler share these declarations through explicit brace imports. Building the compiler needs neither installed bindings nor system header parsing.

| Header | Functions exposed to callers |
|---|---|
| [arpa/inet.h](../bindings/arpa/inet.h.xlls) | inet_pton, inet_ntop and text buffer capacities |
| [sys/socket.h](../bindings/sys/socket.h.xlls) | Socket descriptors, addresses, options, transfers and shutdown |
| [netdb.h](../bindings/netdb.h.xlls) | getaddrinfo, freeaddrinfo, getnameinfo, gai_strerror, %Addrinfo and conversion flags and errors |
| [netinet/in.h](../bindings/netinet/in.h.xlls) | %SockaddrIn, %SockaddrIn6, IPPROTO_TCP and IPPROTO_UDP |
| [dlfcn.h](../bindings/dlfcn.h.xlls) | dlopen, dlsym, dlerror, dlclose, %DlHandle and loader flags |
| [sys/mman.h](../bindings/sys/mman.h.xlls) | Memory mapping, page protection, synchronization, locking and advice |
| [semaphore.h](../bindings/semaphore.h.xlls) | Named semaphore operations and glibc unnamed semaphores |
| [pthread.h](../bindings/pthread.h.xlls) | pthread_create, pthread_join, pthread_detach, pthread_equal, pthread_self and reader-writer locks |
| [locale.h](../bindings/locale.h.xlls) | setlocale, localeconv and the six C11 category constants |
| [ctype.h](../bindings/ctype.h.xlls) | C11 narrow character predicates and case conversions |
| [wchar.h](../bindings/wchar.h.xlls) | Wide character limits, strings, memory, numeric parsing and multibyte conversions |
| [wctype.h](../bindings/wctype.h.xlls) | C11 wide character predicates, case conversions, named classes and transformations, plus `&WEOF` |
| [stdlib.h](../bindings/stdlib.h.xlls) | malloc, calloc, realloc, aligned_alloc, free, exit, getenv, unsetenv, realpath, mkstemp, mkdtemp, atoi, atol, atoll, strtol, strtoll, strtoul, strtoull, atof, strtod, strtof |
| [math.h](../bindings/math.h.xlls) | Scalar trigonometry, hyperbolic functions, powers, logarithms, scaling, rounding, remainders, error and gamma functions, minimum and maximum, fused multiply-add, decomposition and NaN construction |
| [inttypes.h](../bindings/inttypes.h.xlls) | strtoimax, strtoumax |
| [string.h](../bindings/string.h.xlls) | C11 memory and string functions from §7.24, excluding optional Annex K |
| [strings.h](../bindings/strings.h.xlls) | ffs, strcasecmp, strncasecmp and the legacy bcmp, bcopy, bzero, index, rindex |
| [stdio.h](../bindings/stdio.h.xlls) | printf, fprintf, snprintf, puts, dprintf, fopen, fread, fwrite, fgets, fputs, fgetc, fputc, feof, clearerr, ferror, fclose, tmpfile, fileno, fseek, ftell, rewind, fflush, rename, scanf, fscanf, sscanf |
| [unistd.h](../bindings/unistd.h.xlls) | read, write, getpid, getppid, fork, dup, dup2, close, execvp, _exit, fsync, unlink, readlink, rmdir, link, lseek, access |
| [dirent.h](../bindings/dirent.h.xlls) | opendir, fdopendir, dirfd, readdir, rewinddir, telldir, seekdir, closedir |
| [fcntl.h](../bindings/fcntl.h.xlls) | open, fcntl, access modes and descriptor flags |
| [sys/stat.h](../bindings/sys/stat.h.xlls) | stat, %Stat.mode, S_IFMT, S_IFDIR, S_IFREG, futimens, utimensat |
| [spawn.h](../bindings/spawn.h.xlls) | posix_spawn, posix_spawnp, %SpawnAttr and %SpawnFileActions initialization and destruction, addclose, adddup2 |
| [signal.h](../bindings/signal.h.xlls) | raise, kill, signal and selected signal numbers |
| [sys/wait.h](../bindings/sys/wait.h.xlls) | wait, waitpid, WNOHANG, WUNTRACED, WCONTINUED |
| [sys/time.h](../bindings/sys/time.h.xlls) | gettimeofday, getitimer, setitimer, utimes and interval timer identifiers |
| [time.h](../bindings/time.h.xlls) | clock, clock_gettime, clock_getres, timespec_get, clock identifiers, time, difftime, gmtime, localtime, gmtime_r, localtime_r, mktime, strftime |
| [float.h](../bindings/float.h.xlls) | float and double limits, plus integer metadata for all three precisions |
| [limits.h](../bindings/limits.h.xlls) | integer bounds, CHAR_BIT and MB_LEN_MAX |
| [errno.h](../bindings/errno.h.xlls) | errno_location and shared error codes |
| [mach-o/dyld.h](../bindings/mach-o/dyld.h.xlls) | _NSGetExecutablePath on Darwin |
| [mach/mach_time.h](../bindings/mach/mach_time.h.xlls) | mach_absolute_time on Darwin |

On Darwin, use `&import <mach/mach_time.h> { @mach_absolute_time }` to [sample uptime ticks](../tests/native/mach_time.xlls). Subtract two unsigned 64-bit samples to measure an interval excluding sleep. The units are hardware ticks. Converting to nanoseconds requires the timebase ratio, which this binding omits. Both glibc Linux targets retain the header key and reject the selective import. For a clock with seconds and nanoseconds, see `@clock_gettime` in `<time.h>`.

For `<math.h>`, use the unsuffixed names for `double` and the `f` suffix for `float`. A fixed `float` argument keeps its precision. The [shared consumer](../tests/native/c_bindings.xlls) explicitly narrows the result of `@hypot` with `fptrunc` before calling `@sinf`.

Use `i32` for the C `int` exponent in `ldexp` and `scalbn` and for the result of `ilogb`. The `scalbln` exponent is a signed C `long` (`i64`). Both the `long` and `long long` rounding families return `i64` on these targets, including their single-precision forms. For example, `@llroundf` takes `float` and returns `i64`.

Use a separate writable `i32` slot for the exponent from `@frexp` or `@frexpf` and for the quotient bits from `@remquo` or `@remquof`. Match the integral output of `@modf` to a `double` slot and `@modff` to a `float` slot. Pass the address with `&addr(~slot)`. Both `@nan` and `@nanf` accept a protected NUL-terminated tag. The host chooses how to interpret it.

On glibc Linux link with `xllc build main.xlls -I "${BINDINGS_DIR:-bindings}" -o main -lm`. Put `-lm` after any other inputs that reference math functions. On Darwin use `xllc build main.xlls -I "${BINDINGS_DIR:-bindings}" -o main`. Clang links libSystem by default. If Clang cannot find the SDK, set `export SDKROOT="$(xcrun --show-sdk-path)"`. Importing a header does not add libraries to the link command.

Pass a NUL-terminated, nonempty name without `=` to `@unsetenv`. Removing an absent variable succeeds. Check for -1 on failure. Copy any borrowed `@getenv` values before changing the environment.

In `<stdlib.h>`, managed calls to `@malloc` and `@calloc` return an owner on
success and absence on null. Replace direct nullable assignments and returns
with a checked acquisition. In a function returning a success flag, bind
`%p = &try @malloc(8)` and register `&defer @free(%p)` before another fallible
operation. The [heap consumer](../tests/native/heap.xlls) also checks cleared
storage from `@calloc`. Release each owner once. `@free` consumes it even when
the parameter has no name. Plain unmanaged allocation pointers and null
remain accepted. Raw LLVM calls retain the physical pointer result.

`@realloc` stays unmanaged. When resizing a live allocation, handle a zero
request separately. A null result for size zero does not portably establish
that the input is still live. For a checked nonzero byte count, keep the old
pointer until success, then publish the returned pointer and capacity together.
See the [migration checks](libc-coverage.md#heap-ownership).

For `@aligned_alloc` in `<stdlib.h>`, pass the alignment first and the byte count second. Use an alignment supported by the host and a size that is an integral multiple of it. Both arguments are `size_t` (`i64`). Check for null before use and release the storage with `@free`. The [shared consumer](../tests/native/c_bindings.xlls) passes the result directly to `@free`.

For `<stdlib.h>`, pass a NUL-terminated string with a representable decimal prefix to `@atoi` (signed `i32`), `@atol` or `@atoll` (signed `i64` on these targets). These calls provide no end pointer or reliable error indication.

Use `@strtol` or `@strtoll` for a signed `i64` result with an optional end pointer. Pass a NUL-terminated string, a separate writable slot such as `&addr(~tail)` where `~tail: ptr(&const i8)`, and base zero or 2 through 36. Pass `null` to discard the end pointer. Keep the slot disjoint from the input to respect C `restrict`. The stored pointer borrows the original bytes, including when no digits were consumed and it points to the start. Read it only while the string is live. See the [shared consumer](../tests/native/c_bindings.xlls).

Use `@strtoul` or `@strtoull` for an unsigned result with the same input, end slot and base rules. LLVM represents the full unsigned range in `i64`. Use unsigned operations such as `icmp ult` for ordering, `udiv` for division and `urem` for the remainder.

For floating conversions, `@atof` returns `double` without an end pointer. Use `@strtod` for `double` or `@strtof` for `float` with an optional end slot and no base argument. The same protection and lifetime rules apply to the suffix. The [long double ABI](https://github.com/jacogr/xllc-bindings-libc/issues/8) varies across targets, so the catalogue omits `strtold`.

For `<inttypes.h>`, use `@strtoimax` for signed `intmax_t` and `@strtoumax` for unsigned `uintmax_t`. Both use `i64` on the supported targets. The same end-slot and lifetime rules apply. A conversion can pass its protected suffix directly to the next conversion.

Use `@setlocale(&LC_ALL, &z"C")` to select the C locale for the process.
Pass null as the second argument to query a category. A null result indicates
failure. Copy the borrowed name before the next call to `@setlocale`.
`@localeconv()` lends a read-only opaque `%Lconv` pointer. A locale change
or another call to `@localeconv` may overwrite its data. Never modify or free
either result.

For `<ctype.h>`, pass EOF or an unsigned byte promoted to C `int`. Use `zext i8 %byte to i32` for a byte loaded from storage. Test classification results against zero because the implementation can return a mask. The [import example](../tests/native/c_bindings.xlls) uses the callable symbols even when the SDK also provides function-like macros.

For `<wctype.h>`, pass a valid wide character in the current locale or `&WEOF` as `i32`. Infer the result of `@wctype` or `@wctrans` and pass it to the corresponding `@iswctype` or `@towctrans` call. The [descriptor types vary by OS](libc-coverage.md#b3-wide-characters). Check that a requested name is supported before using its descriptor. Use the same locale for lookup and use.

Use `memmove` when the source and destination may overlap. `memcpy` requires non-overlapping ranges. Both accept a read-only source as `ptr(&const)`. Source qualifiers do not enforce C `restrict` or emit LLVM `noalias`. Both copy functions and `memset` return the writable destination. A non-null `memchr` result points into the input and retains read-only access, even when the caller supplied mutable storage. Lengths count bytes and include embedded zeros.

For the following C `restrict` contracts, keep the writable range separate from the source or delimiter set. XLLC checks pointer access. Callers must also provide enough storage and prevent overlap.

- `strcpy` and `strcat` copy the terminating NUL. For `strncat`, reserve room for the existing prefix, the appended bytes and a terminator. The count limits only the appended source bytes.
- `strncpy` writes the full count, padding short inputs with zeros. A full-width result may lack a terminator. The copy and append functions return the writable destination.
- `strtok` modifies the input in place. A token borrows that writable storage. Pass null to resume the same scan. Keep the buffer live and avoid interleaving scans because the function saves its position internally.
- `strxfrm` returns the required length excluding the terminator. A zero capacity permits a null destination. Only use the output as a string if the return value is less than the supplied capacity.

A successful `strchr`, `strpbrk`, `strrchr` or `strstr` call returns a read-only pointer into its first string. Check for null before reading a possible miss. A match shares the original string’s lifetime and cannot be freed independently. These declarations keep the result read-only even when the caller supplied a writable buffer.

The separate [`strings.h` catalogue](libc-coverage.md#b1-strings-header) places the **source first** in `bcopy`. It accepts overlapping ranges. Only the second pointer is writable. Use `bcmp` for equality and `memcmp` for ordering. Like `strchr` and `strrchr`, the legacy `index` and `rindex` functions return read-only matches.

Treat the message returned by `@strerror` as a read-only loan from libc. Do not write to it or free it. Copy the text if it must survive another error lookup or the end of the calling thread. The compiler protects the bytes through `ptr(&const i8)` but cannot enforce that lifetime. See the [Linux lifetime rules](https://man7.org/linux/man-pages/man3/strerror.3.html).

The original C9 audit covers 40 compiler externals on Darwin and 39 on Linux. The original eight disk functions overlap on `free`, `memcpy`, `strlen` and `strcmp`, giving 44 and 43 distinct physical functions respectively. The directory stream subset adds three functions for [binding inspection](https://github.com/jacogr/xllc/blob/90db590a8dc4c9e4901aefcc2077b3e47feba2b3/docs/tooling.md#inspect-the-active-bindings). On Darwin arm64, `d_type` and `d_name` start at offsets 20 and 21. On glibc arm64 and x86-64 they start at 18 and 19. The returned entry is borrowed until the next read or close on that stream.

Both hosts use 64-bit `size_t`, `ssize_t`, `long` and `off_t`, 32-bit C `int` and opaque stream pointers. `%Timespec` contains two signed 64-bit fields. Apply C default promotions to explicit variadic calls, including `fcntl`. `strlen`, both arguments to `strcmp` and the input paths to `opendir` and `realpath` take NUL-terminated strings as `ptr(&const i8)`. A caller-provided `realpath` destination must be writable. The compiler retains its plain Darwin `realpath` spelling and frees the allocation returned for a null destination.

Keep the `@fgetc` result as `i32` until checking for EOF. Use `@feof` and `@ferror` to distinguish end of file from an error. Pass a C `int` to `@fputc` before the stream argument. The [shared consumer](../tests/native/c_bindings.xlls) uses `@rewind` to switch from writing to reading. `@ftell` returns the signed C `long` position as `i64`. `@clearerr` clears the stream indicators.

Stream operations use `ptr(%FILE)`. Importing `@tmpfile` and `@fclose` is enough to pass an inferred stream between them. Select `%FILE` too when writing the type explicitly, or use `ptr(io::%FILE)` with `&import <stdio.h> as io`. A known pointer to another named handle fails the stream argument check. `fopen` borrows its path and mode as `ptr(&const i8)`. `fwrite` reads from `ptr(&const)`. `fread` requires a writable `ptr` destination. These access annotations preserve the C pointer ABI.

For file descriptors, `write` accepts a `ptr(&const)` source and `read` requires a writable `ptr` destination. Both transfer explicit byte counts.

`@fopen` returns `&owned(failure = null) ptr(%FILE)`. Bind the stream on success and consume it once. `@fclose` consumes the stream even if it reports an error. Check its `i32` status separately and never retry with the same handle. The [caller fixture](../tests/native/streams.xlls) returns the status directly and reports acquisition failure on a separate path. `@tmpfile` still requires a manual null check.

Pass `@fgets` a writable byte buffer, a positive `i32` capacity including room for the terminating NUL, and the stream. Keep the capacity within the allocation. Check the result for null before use. A successful call returns a writable pointer to the same buffer, which remains owned by the caller after the stream closes. `@fputs` accepts a read-only NUL-terminated string and leaves newline handling to the caller. For both functions keep the byte range separate from storage used by the stream to satisfy C `restrict`.

Use explicit LLVM calls for formatted I/O. Pass a read-only NUL-terminated format. For output, promote a `float` to `double` with `fpext` and narrow integers to C `int` with `sext` or `zext` according to signedness. The [shared consumer](../tests/native/c_bindings.xlls) passes both promoted types to `@snprintf`. Supply a writable buffer and its `i64` byte capacity including the terminator. Keep the destination disjoint from the format and any string inputs. A negative result indicates failure. A nonnegative result at least as large as capacity indicates that the full string did not fit. For `@fprintf`, pass the stream before the format and keep the format separate from stream storage.

Import `@scanf`, `@fscanf` and `@sscanf` by their portable names. [OS guards](https://github.com/jacogr/xllc/blob/90db590a8dc4c9e4901aefcc2077b3e47feba2b3/docs/inputs.md#host-guards) select direct Darwin calls or glibc’s `__isoc99_` symbols. On glibc the physical names are also importable. For example, `@scanf` and `@__isoc99_scanf` refer to the same declaration. Supply writable pointers matching the format, such as a pointer to `i32` for `%d`, `float` for `%f` or `double` for `%lf`. Bound string fields to leave space for the terminator. Keep input, format and output storage separate and check the assignment count before reading outputs. Explicit LLVM calls leave these contracts with the caller.

Use `@clock_gettime(&CLOCK_MONOTONIC, &addr(~sample))` with caller-owned
`~sample: %Timespec` for elapsed time. Check for zero before reading
`~sample/tv_sec` (seconds) and `~sample/tv_nsec` (nanoseconds within the second).
For clock resolution, pass writable `%Timespec` storage on every supported
host with `@clock_getres(&CLOCK_MONOTONIC, &addr(~sample))`. Passing null
can crash on Darwin arm64. Check for zero before reading the result. To sample
UTC with C11, call `@timespec_get(&addr(~sample), &TIME_UTC)` and check for
`&TIME_UTC` on success.

`@clock()` returns process CPU ticks as `i64`. Check for the all-ones error
value before converting with `&CLOCKS_PER_SEC`. Use unsigned conversion on
Darwin and signed conversion on glibc. The process and thread CPU clock
identifiers instead select `%Timespec` readings via `@clock_gettime`.

Use a signed `i64` for `time_t` seconds. `@time` can store the result in a
writable slot or accept null. `@difftime` returns the difference in seconds
as a `double`. For UTC, pass a pointer to the seconds and caller-owned
`%Tm` storage to `@gmtime_r`. Use `@localtime_r` for local time. Check the
returned pointer for null before reading the record. The year counts from
1900 and the month counts from zero.

`@gmtime` and `@localtime` return borrowed, read-only pointers into static
storage that another conversion can overwrite. Never free those pointers.
Even in a caller-owned record, `tm_zone` borrows the zone name. Copy the
name if it must survive changes to the timezone. `@mktime` interprets and
normalizes a writable record in local time. Use `@strftime` with a separate
writable output buffer, its byte capacity, a format and a readable record.
A zero result gives no usable length.

For wall time in microseconds, import `%Timeval` and `@gettimeofday` from
`<sys/time.h>`. Call `@gettimeofday(&addr(~now), null)` with writable
`~now: %Timeval` and check for zero. The first field holds seconds. The
fractional field `tv_usec` uses `i32` on Darwin and `i64` on glibc.
For `@utimes`, supply a path and a pointer to the first of two consecutive
`%Timeval` records in access and modification order, or null for current time.

`@getitimer` writes to an `%Itimerval` record. Its `it_interval` field holds
the repeat interval and `it_value` holds the remaining time. `@setitimer`
changes the process timer and accepts a separate output for the old settings
or null. A timer expiration can deliver a signal to the process.

Use an explicit variadic call for `@open`. Combine one access mode with any
optional flags using `or i32`. To read an existing file with a NUL-terminated
path in `%path`, import `@open`, `&O_RDONLY` and `&O_CLOEXEC` from `<fcntl.h>`.

```llvm
%flags = or i32 &O_RDONLY, &O_CLOEXEC
%fd = call i32 (ptr, i32, ...) @open(ptr %path, i32 %flags)
```

Add `&O_DIRECTORY` to require a directory and `&O_NOFOLLOW` to reject a
symlink in the final path component. Import both from `<fcntl.h>`.
Check for `-1` before using the descriptor. Zero is valid. Close each successful
open with `@close`. Both declarations retain manual ownership pending
[variadic acquisition support](libc-coverage.md#variadic-open). When using `&O_CREAT`, pass the mode as a third `i32`
operand even on Darwin arm64, where C promotes the narrower `mode_t`.
Combine `&S_IRUSR` and `&S_IWUSR` for owner read and write permission.
The process umask can remove requested permissions. Use `&O_EXCL` with
`&O_CREAT` to fail if the path already exists. The [consumer](../tests/native/c_bindings.xlls)
uses this combination before reopening the file without a mode argument.

`&F_GETFL` and `&F_SETFL` operate on file status flags. Use `&F_GETFD` and
`&F_SETFD` for descriptor flags such as `&FD_CLOEXEC`.

Use `@getpid()` and `@getppid()` for process and parent IDs. Prefer
`@waitpid` with a specific child ID when another caller may also own children.
`@wait` can collect any child. Both accept null when no status is needed.
Otherwise pass a writable `i32` slot and read it only after a positive result.
With `&WNOHANG`, zero means no requested status is available yet. A stopped
or continued child still needs a terminal wait. The [process library](https://github.com/jacogr/xllc/blob/90db590a8dc4c9e4901aefcc2077b3e47feba2b3/src/lib/process.xlls)
decodes terminal statuses and retries interrupted waits.

Use `@posix_spawn` with an executable path or `@posix_spawnp` to search
PATH for a bare name. Supply a writable `i32` child ID and null-terminated
argument and environment vectors. Pass null for default file actions or
attributes. For custom file actions, initialize `%SpawnFileActions` with
`@posix_spawn_file_actions_init` before appending close or dup2 operations.
Initialize `%SpawnAttr` with `@posix_spawnattr_init`. Keep both objects in
place, leave their storage to libc and call the matching destroy function
once for each successful initialization.

Spawn calls return an error number directly. Only a zero result supplies a
child ID. Collect that child with `@waitpid` even if releasing the spawn
objects fails. See the [process fixture](https://github.com/jacogr/xllc/blob/90db590a8dc4c9e4901aefcc2077b3e47feba2b3/tests/native/process.xlls).

Use `@raise` for the calling thread or `@kill` with a positive process ID
for a specific process. Pass a `void (i32)` handler to `@signal`. Its return
value can represent a previous handler, a default or ignored disposition,
or installation failure. Never call it without establishing that it is
a real handler. The [process fixture](https://github.com/jacogr/xllc/blob/90db590a8dc4c9e4901aefcc2077b3e47feba2b3/tests/native/process.xlls) installs
a handler only in a child and exits through `@_exit`.

Use `@read` with an `i32` descriptor, writable byte storage and an `i64` byte
count. The signed `i64` result is the number of bytes read or a negative
error. A positive-length read can return fewer bytes than requested or zero
at end of file.

`@fileno` lends the stream's descriptor. Use `@dup` to acquire a separate
descriptor before `@fclose` if you need to keep the file open. Check for a
negative result and close a successful duplicate with `@close`. The two
descriptors share a file offset. The [consumer](../tests/native/c_bindings.xlls)
closes the stream before repositioning the duplicate with `@lseek`.

Import floating bounds with `&import <float.h> { &FLT_MIN, &DBL_TRUE_MIN }`.
Use `float` for `&FLT_MIN` and `double` for `&DBL_TRUE_MIN`. The `MIN` values
are the smallest positive normal numbers. The `TRUE_MIN` values include
subnormals. Use `i32` for precision, radix, exponent and subnormal metadata.
For long double, import integer metadata such as `&LDBL_MANT_DIG` and
`&LDBL_DECIMAL_DIG`. The operand limits remain deferred.

Import integer bounds with `&import <limits.h> { &INT_MIN, &ULLONG_MAX }`.
Use `i32` for the promoted character, short and int limits and `i64` for long
and long long. The operands are decimal constants. Choose signed or unsigned
LLVM operations to match the value. Use explicit signed or unsigned character
bounds since compiler options can override plain `char` signedness.

Import error numbers such as `&EDOM`, `&ERANGE` and `&EILSEQ` from `<errno.h>`. Values follow the selected OS.

`@errno_location` returns the thread's `ptr(i32)` through Darwin's `@__error` or glibc's `@__errno_location`. Read it immediately after an error. Each platform also exposes its physical name alongside `@errno_location`.

The `@skip` comments record deliberate omissions. Both hosts use the accessor for the `errno` macro and the process library for `WIFEXITED`, `WEXITSTATUS`, `WIFSIGNALED` and `WTERMSIG`. Linux also omits Darwin's `F_GETPATH` and `_NSGetExecutablePath` in favor of procfs. Host selection preserves these comments for review.

Use `@exit(i32)` for normal C process termination. The following example selects it directly and looks up the string operation through a namespace.

```llvm
&import <stdlib.h> { @exit }
&import <string.h> as text

; Exit with the byte length of the string.
define i32 @main() {
    %length = text::@strlen(&z"abc")
    %status = trunc i64 %length to i32
    @exit(%status)
    unreachable
}
```

### Numeric addresses

Import `&AF_INET` or `&AF_INET6` from `<sys/socket.h>`. Pass the family,
a NUL-terminated numeric string and writable address storage to
`@inet_pton` from `<arpa/inet.h>`. The result is 1 on success, 0 for
invalid text or -1 for an unsupported family. Read the output only on
success. Use an `i32` slot for IPv4 or `[4 x i32]` for IPv6. Both hold
network-order bytes, so leave the byte order unchanged.

Pass the same family and address to `@inet_ntop` with a separate writable
text buffer and its capacity in bytes. Use `&INET_ADDRSTRLEN` for IPv4
or `&INET6_ADDRSTRLEN` for IPv6. The read-only result aliases the buffer
on success and is null on failure. Neither call performs name resolution.

### Socket descriptors and addresses

Close every descriptor returned by `@socket` or `@accept` with `@close`
from `<unistd.h>`. A successful `@socketpair` fills a writable
`[2 x i32]` and transfers both descriptors to the caller. `@shutdown`
disables one or both directions and leaves the descriptor open.

For IPv4 and IPv6, zero the entire address record from `<netinet/in.h>`.
Set the family from `<sys/socket.h>` and the length byte on Darwin.
Store the port in network order. Pass the address of `sin_addr` or
`sin6_addr` to `@inet_pton`. The latter uses four aligned words to hold
16 network bytes. Pass the complete record and its byte length to socket
calls that take a destination.

For address and option outputs, initialize the writable `i32` length slot
with the buffer capacity in bytes. Check the returned length before
reading the output. A returned address length greater than capacity
indicates truncation. For transfers, check the signed `i64` byte count
for errors and partial progress.

### Address lists

Initialize `%Addrinfo` hints to zero before choosing a family, socket type
and flags. Use `&AI_NUMERICHOST` and `&AI_NUMERICSERV` together for numeric
input. Check the return code from `@getaddrinfo` before using its output.
Zero indicates success. Pass other codes to `@gai_strerror` and copy the
borrowed message before another lookup or thread exit. For `&EAI_SYSTEM`,
save errno before another call.

Keep the list head while following `ai_next`. The address and optional
canonical name borrow storage from the list. Pass `ai_addr` and
`ai_addrlen` to `@getnameinfo` with `&NI_NUMERICHOST` and
`&NI_NUMERICSERV` for numeric output. Supply separate buffers and byte
capacities, using null and zero for an unwanted output. Release the list
once with `@freeaddrinfo` after the last use of its contents.

### Thread lifecycle

Import `%Pthread` from `<pthread.h>` for the handle slot. Pass its address,
null for default attributes, a `ptr(ptr (ptr))` worker and a live argument
to `@pthread_create`. Check the returned error number directly. Only zero
provides a thread handle. Use `@pthread_equal` to compare live handles.

Join a joinable worker exactly once or detach it. A successful join
synchronizes the worker's writes and optionally returns its pointer through
a writable slot. Keep the argument alive until the worker has finished.
A detached worker needs its own lifetime arrangement. Never return the
address of the worker's stack storage.

Darwin supplies pthreads through libSystem. On Linux use `-pthread` when
linking with Clang. Use null or native attributes because the glibc
attribute size varies by architecture.

### Reader-writer locks

Initialize a `%PthreadRwlock` at a stable address with
`@pthread_rwlock_init`. Use null for default attributes. If supplying
`%PthreadRwlockAttr`, initialize and destroy that object separately.
Check the returned error number before using an initialized object.

Pair every successful acquisition with `@pthread_rwlock_unlock` on the
same thread. A failed try-lock gives no ownership. Destroy the unlocked
object after all participants have finished. Never copy a live lock or
read its storage field.

### Dynamic loading

Import `@dlopen`, `@dlsym`, `@dlerror` and `@dlclose` from `<dlfcn.h>`.
On Linux place `-ldl` after the objects that reference the loader. Darwin
provides these functions through libSystem.

1. Pass a NUL-terminated library path and flags to `@dlopen`. Combine
   `&RTLD_NOW` with `&RTLD_LOCAL` for immediate binding and local visibility.
   A null result means the open failed.
2. Call `@dlerror()` to clear any earlier error. Pass the live handle and
   NUL-terminated symbol name to `@dlsym`, then call `@dlerror()` again.
   A non-null error message indicates failure. A symbol can have a null
   value even when lookup succeeds.
3. Treat the error message as borrowed read-only text. Copy it before
   another loader operation if you need to keep it. Use a symbol only
   with its known exported type and while the library is open.
4. Call `@dlclose` once for each successful open, including after a failed
   lookup. Check for a zero result. Closing a reference does not guarantee
   immediate unloading.

### Memory mapping

For a private anonymous mapping, pass null for the address, a nonzero
byte length, the desired protection bits, `&MAP_PRIVATE` combined with
`&MAP_ANONYMOUS`, descriptor -1 and offset zero. For a file mapping use
a page-aligned byte offset and a descriptor compatible with the access
mode. Avoid `&MAP_FIXED` unless replacing an existing range is intentional.

Check for `MAP_FAILED` before using the address. On all supported targets,
convert the returned pointer to `i64` and compare it with -1. A null check
alone misses this error. Keep the original address and length for
`@munmap`. After a successful unmap, stop using all pointers into the range.

Use the matching advice constants for each API. `@posix_madvise` takes
`&POSIX_MADV_*` and returns an error number directly. `@madvise` takes
`&MADV_*` and returns -1 on error with errno set. Native advice can
change the contents of a mapping.

### Semaphores

Import the operations from `<semaphore.h>` and the creation flags and
permission bits from `<fcntl.h>`. Link with `-pthread` on Linux.
`@sem_open` takes a name and flags. With `&O_CREAT`, also pass the
promoted mode and initial count as two `i32` arguments. Use `&O_EXCL`
when the name must be new.

Check the returned pointer before use. Darwin returns all bits set
(convert the pointer to `i64` and compare with `-1`). glibc returns
null. Unlink a name you own with `@sem_unlink`. Existing references stay
valid until closed with `@sem_close`. Use `@sem_post` to add a unit,
`@sem_wait` to wait for one, or `@sem_trywait` to avoid blocking.
These operations return zero on success and -1 on error with errno set.

On glibc, initialize caller-owned `%Semaphore` storage with `@sem_init`.
Pass zero for the sharing flag for use within a process. Keep the storage
at a stable address and call `@sem_destroy` after the last user has finished.
Use `@sem_getvalue` only for a snapshot. Darwin supports named handles only.

### Wide strings and conversion state

Store wide strings as NUL-terminated `i32` code units. `@wcslen` excludes the
terminator. Import `&WCHAR_MIN` and `&WCHAR_MAX` from `<wchar.h>` as `i32`.
Wide memory counts are in code units. The signedness of
`wchar_t` varies by target, so use the native comparison functions when
ordering wide characters. Search results and numeric end pointers borrow
the input. Keep it alive while using them. `@wcstok` modifies its input
and saves a cursor into the same buffer.

`@mbrtowc` consumes at most the given byte count. Check its `i64` result
before using the output. Zero indicates the terminator, -1 an encoding
error and -2 an incomplete character. A positive byte count indicates
one decoded character. For `@mbsrtowcs` the destination capacity counts wide
characters. For `@wcsrtombs` it counts bytes. Both take a writable cursor
pointing to read-only input. A complete conversion through the terminator
sets the cursor to null when writing output.

`%Mbstate` is opaque. Pass a compatible state supplied by native code or
null for the conversion function's internal state. Avoid sharing internal
state across concurrent or interleaved conversions. `@mbsinit(null)`
returns nonzero and does not inspect another function's internal state.
Import `&WEOF` from `<wctype.h>`.

### Directory streams

`@opendir` returns `&owned(failure = null) ptr`. Only the successful branch
owns the directory stream. Call `@closedir` exactly once and check its `i32`
status separately. A close error still consumes the stream. A successful
`@fdopendir` takes ownership of its descriptor. Check its result manually
and pass a non-null stream to `@closedir`. On failure the caller keeps the descriptor.
`@dirfd` borrows the descriptor. Leave closing and repositioning to the stream.

Clear errno before `@readdir` to distinguish a null result at end of directory
(errno still zero) from an error. Read the name at `&DirentNameOffset` and
the type byte at `&DirentTypeOffset`. Allow `&DT_UNKNOWN`. Treat the entry as
read-only and copy any data you need before reading again, repositioning or
closing. Never free the entry or assume that a full record is readable.

Pass a position from `@telldir` unchanged to `@seekdir` on the same stream.
Discard saved positions after `@rewinddir`.

### File kinds

Import `%Stat`, `@stat`, `&S_IFMT`, `&S_IFDIR` and `&S_IFREG` from
`<sys/stat.h>`. Call `@stat(%path, &addr(~info))` with a terminated path
and writable `%Stat` storage. It follows the final symlink and needs search
permission on the parent directories. It can classify a path without listing
its parent or opening the target.

Only read `~info/mode` after a zero return. Zero-extend this unsigned field
from i16 on Darwin arm64 or i32 on Linux arm64 and x86-64. Mask it with
`&S_IFMT` before comparing with `&S_IFDIR` or `&S_IFREG`. Other file kinds
can match neither constant. The remaining storage is reserved for libc.
See the [native caller](../tests/native/stat.xlls).

### File timestamps

Import `@futimens` and `@utimensat` from `<sys/stat.h>` and `%Timespec` from
`<time.h>`. Pass null to set both times to the current time. For explicit
times pass the address of a `[2 x %Timespec]` array with access time first
and modification time second. Both calls borrow the pair for the duration
of the call. The standalone header uses `ptr(&const)`, so the caller must
check the element type and count.

Use `@futimens` with a file descriptor or `@utimensat` with a directory
descriptor, a relative path, the timestamp argument and flags. Zero flags
follow the final symlink. Both calls return zero on success.
