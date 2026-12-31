/* Declarations that libmodbus needs from POSIX and that kit/support does not have. Calls that a contract does not model
   are static functions that fail, so the object file has no undefined system calls. Printing does nothing. */
#pragma once
#include <stddef.h>
#include <stdint.h>
#include <stdarg.h>
#ifndef EOVERFLOW
#define EOVERFLOW 75
#endif
#define NOSYS(decl) static inline __attribute__((unused)) int decl { return -1; }
typedef struct cc2lean_file FILE;
#define stderr ((FILE *)0)
#define printf(...) ((void)0)
#define fprintf(...) ((void)0)
#define vfprintf(...) ((void)0)
#define perror(s) ((void)0)
#define snprintf(...) 0
typedef long ssize_t;
struct timeval { long tv_sec; long tv_usec; };
struct timespec { long tv_sec; long tv_nsec; };
#define FD_SETSIZE 1024
typedef struct { uint32_t bits[FD_SETSIZE / 32]; } fd_set;
#define FD_ZERO(s) do { for (int i_ = 0; i_ < FD_SETSIZE / 32; i_++) (s)->bits[i_] = 0; } while (0)
#define FD_SET(f, s) ((s)->bits[(f) / 32] |= 1u << ((f) % 32))
#define FD_ISSET(f, s) ((s)->bits[(f) / 32] >> ((f) % 32) & 1)
typedef uint32_t socklen_t;
struct sockaddr { uint16_t sa_family; char sa_data[14]; };
struct in_addr { uint32_t s_addr; };
struct sockaddr_in { uint16_t sin_family, sin_port; struct in_addr sin_addr; char pad[8]; };
struct in6_addr { uint8_t s6_addr[16]; };
struct sockaddr_in6 { uint16_t sin6_family, sin6_port; uint32_t sin6_flowinfo; struct in6_addr sin6_addr; uint32_t sin6_scope_id; };
struct addrinfo { int ai_flags, ai_family, ai_socktype, ai_protocol; socklen_t ai_addrlen; struct sockaddr *ai_addr; char *ai_canonname; struct addrinfo *ai_next; };
#define AF_UNSPEC 0
#define AF_INET 2
#define PF_INET 2
#define AF_INET6 10
#define SOCK_STREAM 1
#define SOL_SOCKET 1
#define SO_REUSEADDR 2
#define SO_ERROR 4
#define IPPROTO_IP 0
#define IPPROTO_TCP 6
#define TCP_NODELAY 1
#define IP_TOS 1
#define IPTOS_LOWDELAY 0x10
#define MSG_DONTWAIT 0x40
#define MSG_NOSIGNAL 0x4000
#define SHUT_RDWR 2
#define AI_PASSIVE 1
#define INADDR_ANY 0
#define INET_ADDRSTRLEN 16
#define INET6_ADDRSTRLEN 46
#define NI_MAXHOST 1025
#define NI_MAXSERV 32
static inline uint16_t htons(uint16_t x) { return (uint16_t)(x << 8 | x >> 8); }
static inline uint32_t htonl(uint32_t x) { return x << 24 | (x & 0xff00) << 8 | (x >> 8 & 0xff00) | x >> 24; }
NOSYS(nanosleep(const struct timespec *a, struct timespec *b))
NOSYS(close(int s))
NOSYS(shutdown(int s, int h))
NOSYS(socket(int a, int b, int c))
NOSYS(connect(int s, const struct sockaddr *a, socklen_t n))
NOSYS(bind(int s, const struct sockaddr *a, socklen_t n))
NOSYS(listen(int s, int n))
NOSYS(accept(int s, struct sockaddr *a, socklen_t *n))
NOSYS(setsockopt(int s, int l, int o, const void *v, socklen_t n))
NOSYS(getsockopt(int s, int l, int o, void *v, socklen_t *n))
NOSYS(inet_pton(int f, const char *s, void *d))
NOSYS(getaddrinfo(const char *n, const char *s, const struct addrinfo *h, struct addrinfo **r))
static inline void freeaddrinfo(struct addrinfo *a) {}
static inline const char *inet_ntop(int f, const void *a, char *d, socklen_t n) { return 0; }
#ifndef CC2LEAN_IO
NOSYS(select(int n, fd_set *r, fd_set *w, fd_set *e, struct timeval *t))
static inline ssize_t send(int s, const void *b, size_t n, int f) { return -1; }
static inline ssize_t recv(int s, void *b, size_t n, int f) { return -1; }
#endif
#include <string.h>
#include <stdlib.h>
static inline char *cc2lean_strdup(const char *s) { char *p = malloc(strlen(s) + 1); return p ? strcpy(p, s) : p; }
#define strdup cc2lean_strdup
#define strerror(e) ((char *)"")
