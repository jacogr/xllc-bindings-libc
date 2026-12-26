// Copyright (c) 2026 xllc contributors
// SPDX-License-Identifier: MIT OR Apache-2.0

#define _DEFAULT_SOURCE
#define _DARWIN_C_SOURCE
#include <stddef.h>
#include <sys/stat.h>

// Check pointer qualifiers before LLVM erases the pointees.
_Static_assert(_Generic(&stat, int (*)(const char *, struct stat *): 1, default: 0), "stat prototype");
_Static_assert(_Generic(((struct stat *)0)->st_mode, unsigned short: 1, unsigned int: 1, default: 0),
               "unsigned mode");

// Refuse to let libc fill storage until the caller's layout matches the host.
int stat_layout(size_t size, size_t alignment, size_t offset, size_t width) {
	return size == sizeof(struct stat) && alignment == _Alignof(struct stat)
	    && offset == offsetof(struct stat, st_mode) && width == sizeof(((struct stat *)0)->st_mode);
}
