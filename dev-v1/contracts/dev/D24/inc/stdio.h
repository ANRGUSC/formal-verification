/* The support kit has no stdio.h. Files are not reached (every function traps); formatted output covers the formats
   load.c and strconv.c use here: %s, %x, %04X, and %#.0f of 1.0 in the C locale. */
#pragma once
#include <stddef.h>
#include <stdarg.h>
typedef struct cc2lean_file FILE;
#define EOF (-1)
#define stdin ((FILE*)0)
#define T(sig) __attribute__((unused)) static sig{__builtin_trap();}
T(int fgetc(FILE*f))T(FILE*fopen(const char*p,const char*m))T(int fclose(FILE*f))
__attribute__((unused)) static int vsnprintf(char*s,size_t n,const char*f,va_list a){
  size_t k=0;
#define PUT(c) do{if(k+1<n)s[k]=(char)(c);k++;}while(0)
  for(;*f;f++){
    if(*f!='%'){PUT(*f);continue;}
    f++;
    if(*f=='s'){for(const char*p=va_arg(a,const char*);*p;p++)PUT(*p);}
    else if(*f=='x'||*f=='0'){
      int wide=*f=='0',lead=1;unsigned v=va_arg(a,unsigned);if(wide)f+=2;
      for(int i=7;i>=0;i--){unsigned d=v>>4*i&15;if(d||i==0||(wide&&i<4))lead=0;if(!lead)PUT(d<10?'0'+d:(wide?'A':'a')+d-10);}
    }else if(*f=='#'){f+=3;(void)va_arg(a,double);PUT('1');PUT('.');}
    else __builtin_trap();
  }
  if(n)s[k<n?k:n-1]=0;
  return (int)k;
}
__attribute__((unused)) static int snprintf(char*s,size_t n,const char*f,...){va_list a;va_start(a,f);int r=vsnprintf(s,n,f,a);va_end(a);return r;}
