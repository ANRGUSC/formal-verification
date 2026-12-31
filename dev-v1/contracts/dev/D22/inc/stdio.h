/* The support kit has no stdio.h. Only what the jansson headers need to compile. */
#pragma once
#include <stddef.h>
#include <stdarg.h>
typedef struct cc2lean_file FILE;
#define EOF (-1)
/* Not reached from this function: formatted output is only used by jsonp_error_vset. */
static inline int vsnprintf(char*s,size_t n,const char*f,va_list a){(void)s;(void)n;(void)f;(void)a;__builtin_trap();}
