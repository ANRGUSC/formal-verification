#pragma once
#include <stddef.h>
void *malloc(size_t);void *calloc(size_t,size_t);void *realloc(void*,size_t);void free(void*);void abort(void);void exit(int);char *getenv(const char*);long strtol(const char*,char**,int);unsigned long strtoul(const char*,char**,int);long long strtoll(const char*,char**,int);unsigned long long strtoull(const char*,char**,int);double strtod(const char*,char**);int abs(int);int rand(void);void srand(unsigned);
unsigned cc2lean_frees_get(void);extern unsigned cc2lean_frees;void cc2lean_reset(void);
#define EXIT_FAILURE 1
#define EXIT_SUCCESS 0
#define RAND_MAX 2147483647
