/* Freestanding support shared by every C shim. Plain loops, one definition for all targets. */
#include <stddef.h>
#include <stdint.h>
#include <string.h>
#include <stdlib.h>
void *memcpy(void *d,const void *s,size_t n){unsigned char *a=d;const unsigned char *b=s;for(size_t i=0;i<n;i++)a[i]=b[i];return d;}
void *memmove(void *d,const void *s,size_t n){unsigned char *a=d;const unsigned char *b=s;if(a<b)for(size_t i=0;i<n;i++)a[i]=b[i];else for(size_t i=n;i>0;i--)a[i-1]=b[i-1];return d;}
void *memset(void *d,int c,size_t n){unsigned char *a=d;for(size_t i=0;i<n;i++)a[i]=(unsigned char)c;return d;}
int memcmp(const void *p,const void *q,size_t n){const unsigned char *a=p,*b=q;for(size_t i=0;i<n;i++)if(a[i]!=b[i])return a[i]<b[i]?-1:1;return 0;}
void *memchr(const void *p,int c,size_t n){const unsigned char *a=p;for(size_t i=0;i<n;i++)if(a[i]==(unsigned char)c)return (void*)(a+i);return 0;}
size_t strlen(const char *s){size_t n=0;while(s[n])n++;return n;}
int strcmp(const char *a,const char *b){size_t i=0;while(a[i]&&a[i]==b[i])i++;return (int)(unsigned char)a[i]-(int)(unsigned char)b[i];}
int strncmp(const char *a,const char *b,size_t n){for(size_t i=0;i<n;i++){if(a[i]!=b[i])return (int)(unsigned char)a[i]-(int)(unsigned char)b[i];if(!a[i])return 0;}return 0;}
char *strchr(const char *s,int c){for(;;s++){if(*s==(char)c)return (char*)s;if(!*s)return 0;}}
char *strcpy(char *d,const char *s){size_t i=0;while((d[i]=s[i]))i++;return d;}
char *strncpy(char *d,const char *s,size_t n){size_t i=0;for(;i<n&&s[i];i++)d[i]=s[i];for(;i<n;i++)d[i]=0;return d;}
/* Allocator model: a bump arena that never reuses memory. free() does nothing. Exhaustion returns NULL. */
#ifndef CC2LEAN_ARENA
#define CC2LEAN_ARENA 4096
#endif
static _Alignas(16) unsigned char cc2lean_arena[CC2LEAN_ARENA];
static size_t cc2lean_used;
unsigned cc2lean_frees;
void cc2lean_reset(void){cc2lean_used=0;cc2lean_frees=0;}
void *malloc(size_t n){size_t m=(n+15u)&~(size_t)15u;if(m<n||m+16u>CC2LEAN_ARENA-cc2lean_used)return 0;unsigned char *p=cc2lean_arena+cc2lean_used;*(size_t*)(void*)p=n;cc2lean_used+=m+16u;return p+16;}
void *calloc(size_t a,size_t b){if(b&&a>(size_t)-1/b)return 0;void *p=malloc(a*b);if(p)memset(p,0,a*b);return p;}
void free(void *p){if(p)cc2lean_frees++;}
void *realloc(void *p,size_t n){if(!p)return malloc(n);size_t o=*(size_t*)(void*)((unsigned char*)p-16);void *q=malloc(n);if(q){memcpy(q,p,o<n?o:n);cc2lean_frees++;}return q;}
