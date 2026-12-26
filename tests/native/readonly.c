// Copyright (c) 2026 xllc contributors
// SPDX-License-Identifier: MIT OR Apache-2.0

// Use the XSI realpath declaration on both Darwin and glibc.
#define _XOPEN_SOURCE 700
#include <dirent.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

// Check pointee qualifiers before Clang erases them in the LLVM address probe.
#define CHECK(name, type) _Static_assert(_Generic(&name, type: 1, default: 0), #name)
CHECK(memcpy, void *(*)(void *, const void *, size_t));
CHECK(strlen, size_t (*)(const char *));
CHECK(strcmp, int (*)(const char *, const char *));
CHECK(opendir, DIR *(*)(const char *));
CHECK(realpath, char *(*)(const char *, char *));
CHECK(fopen, FILE *(*)(const char *, const char *));
CHECK(fwrite, size_t (*)(const void *, size_t, size_t, FILE *));
CHECK(fread, size_t (*)(void *, size_t, size_t, FILE *));
CHECK(write, ssize_t (*)(int, const void *, size_t));
CHECK(read, ssize_t (*)(int, void *, size_t));
