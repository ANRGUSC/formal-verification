/* The support kit has no stdio.h. Only what the jansson sources need to compile. */
#pragma once
#include <stddef.h>
#include <stdarg.h>
typedef struct cc2lean_file FILE;
#define EOF (-1)
/* Not reached: only jsonp_loop_check formats, for copies and comparisons. */
__attribute__((unused)) static int snprintf(char*s,size_t n,const char*f,...){__builtin_trap();}
__attribute__((unused)) static int vsnprintf(char*s,size_t n,const char*f,va_list a){__builtin_trap();}
