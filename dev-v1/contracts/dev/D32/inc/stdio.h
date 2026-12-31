#pragma once
#include <stddef.h>
#include <stdarg.h>
typedef struct cc2lean_file FILE;
extern FILE *stderr,*stdout;
int fprintf(FILE*,const char*,...);int vfprintf(FILE*,const char*,va_list);int printf(const char*,...);int snprintf(char*,size_t,const char*,...);int vsnprintf(char*,size_t,const char*,va_list);
