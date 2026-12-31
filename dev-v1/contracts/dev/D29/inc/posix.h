/* The support kit has no POSIX headers. This gives modbus-tcp.c the declarations it needs to compile unchanged.
   Every function traps: none is reached except those the shim defines itself. */
#pragma once
#include <stddef.h>
#include <stdint.h>
#include <stdarg.h>
#include <errno.h>
__attribute__((unused)) static int cc2lean_errno;
#define errno cc2lean_errno
#include <stdlib.h>
#include <string.h>
typedef ptrdiff_t ssize_t;typedef uint32_t socklen_t;typedef struct{uint32_t b[32];}fd_set;typedef struct cc2lean_file FILE;
struct timeval{int64_t tv_sec;int32_t tv_usec;};
struct sockaddr{uint16_t sa_family;char sa_data[14];};struct in_addr{uint32_t s_addr;};
struct sockaddr_in{uint16_t sin_family,sin_port;struct in_addr sin_addr;char sin_zero[8];};struct sockaddr_storage{uint16_t ss_family;uint64_t pad[15];};
struct addrinfo{int ai_flags,ai_family,ai_socktype,ai_protocol;socklen_t ai_addrlen;struct sockaddr*ai_addr;char*ai_canonname;struct addrinfo*ai_next;};
typedef struct{uint32_t b[4];}sigset_t;struct sigaction{void(*sa_handler)(int);sigset_t sa_mask;int sa_flags;};
#define stderr ((FILE*)0)
#define AF_UNSPEC 0
#define AF_INET 2
#define SOCK_STREAM 1
#define SOL_SOCKET 1
#define SO_REUSEADDR 2
#define SO_ERROR 4
#define IPPROTO_IP 0
#define IPPROTO_TCP 6
#define SOL_TCP 6
#define TCP_NODELAY 1
#define IP_TOS 1
#define INADDR_ANY 0u
#define INET_ADDRSTRLEN 16
#define IPTOS_LOWDELAY 16
#define PF_INET AF_INET
#define EOVERFLOW 75
#define INET6_ADDRSTRLEN 46
#define AF_INET6 10
struct in6_addr{uint8_t s6_addr[16];};struct sockaddr_in6{uint16_t sin6_family,sin6_port;uint32_t sin6_flowinfo;struct in6_addr sin6_addr;uint32_t sin6_scope_id;};
#define AI_PASSIVE 1
#define AI_ADDRCONFIG 32
#define MSG_DONTWAIT 0x40
#define MSG_NOSIGNAL 0x4000
#define SHUT_RDWR 2
#define SIGPIPE 13
#define SIG_IGN ((void(*)(int))1)
#define FD_SETSIZE 1024
#define FD_ZERO(s) memset((s),0,sizeof(fd_set))
#define FD_SET(f,s) ((s)->b[(f)/32]|=1u<<((f)%32))
#define T(sig) __attribute__((unused)) static sig{__builtin_trap();}
T(int fprintf(FILE*f,const char*s,...))T(int printf(const char*s,...))T(void perror(const char*s))
T(int setsockopt(int s,int l,int o,const void*v,socklen_t n))T(int getsockopt(int s,int l,int o,void*v,socklen_t*n))T(int socket(int d,int t,int p))
T(int connect(int s,const struct sockaddr*a,socklen_t n))T(int bind(int s,const struct sockaddr*a,socklen_t n))T(int listen(int s,int n))
T(int accept(int s,struct sockaddr*a,socklen_t*n))T(ssize_t recv(int s,void*b,size_t n,int f))T(ssize_t send(int s,const void*b,size_t n,int f))
T(int select(int n,fd_set*r,fd_set*w,fd_set*e,struct timeval*t))T(int getaddrinfo(const char*a,const char*b,const struct addrinfo*h,struct addrinfo**r))
T(void freeaddrinfo(struct addrinfo*a))T(int inet_pton(int f,const char*s,void*d))T(const char*inet_ntop(int f,const void*s,char*d,socklen_t n))
T(uint16_t htons(uint16_t x))T(uint32_t htonl(uint32_t x))T(int ioctl(int f,unsigned long r,...))T(int sigemptyset(sigset_t*s))
T(int sigaction(int n,const struct sigaction*a,struct sigaction*o))T(char*cc2lean_strdup(const char*s))
#define strdup cc2lean_strdup
int close(int);int shutdown(int,int);
#define close cc2lean_close
#define shutdown cc2lean_shutdown
static int cc2lean_close(int);static int cc2lean_shutdown(int,int);
