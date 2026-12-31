#include <stdint.h>
#include <stddef.h>
#include <string.h>
/* Operating-system stubs. Each one counts its calls, and rec[7] counts calls with unexpected arguments. */
static uint8_t rec[8];
static int32_t s_fd,s_nread;static const uint8_t*s_data;static uint64_t s_sec;static uint32_t s_usec,s_pid,s_other;static uint8_t s_wait;
struct timeval{long long tv_sec;long tv_usec;};
#define O_RDONLY 0
#define open cc_open
#define read cc_read
#define close cc_close
#define gettimeofday cc_gettimeofday
#define getpid cc_getpid
#define sched_yield cc_sched_yield
extern volatile uint32_t hashtable_seed;
static int cc_open(const char*p,int f){rec[1]++;if(f!=O_RDONLY||strcmp(p,"/dev/urandom"))rec[7]++;return s_fd;}
static ptrdiff_t cc_read(int fd,void*b,size_t n){rec[2]++;if(fd!=s_fd||n!=4)rec[7]++;for(int32_t i=0;i<s_nread;i++)((uint8_t*)b)[i]=s_data[i];return s_nread;}
static int cc_close(int fd){rec[3]++;if(fd!=s_fd)rec[7]++;return 0;}
static int cc_gettimeofday(struct timeval*t,void*z){rec[4]++;if(z)rec[7]++;t->tv_sec=(long long)s_sec;t->tv_usec=(long)s_usec;return 0;}
static int cc_getpid(void){rec[5]++;return (int)s_pid;}
/* The thread that is already seeding finishes during call number s_wait. */
static int cc_sched_yield(void){rec[6]++;if(rec[6]==s_wait)hashtable_seed=s_other;return 0;}
#if __GCC_ATOMIC_INT_LOCK_FREE != 2
/* Targets without atomic instructions call these library functions. There is a single thread here. */
uint8_t cc_xchg1(volatile void*p,uint8_t v,int o)__asm__("__atomic_exchange_1");
uint8_t cc_xchg1(volatile void*p,uint8_t v,int o){uint8_t r=*(volatile uint8_t*)p;*(volatile uint8_t*)p=v;return r;}
uint32_t cc_load4(const volatile void*p,int o)__asm__("__atomic_load_4");
uint32_t cc_load4(const volatile void*p,int o){return *(const volatile uint32_t*)p;}
void cc_store4(volatile void*p,uint32_t v,int o)__asm__("__atomic_store_4");
void cc_store4(volatile void*p,uint32_t v,int o){*(volatile uint32_t*)p=v;}
#endif
#include "hashtable_seed.c"
uint32_t cc2lean_D01(uint32_t seed,uint32_t cur,uint8_t init,uint8_t wait,uint32_t other,int32_t fd,int32_t nread,uint64_t sec,uint32_t usec,uint32_t pid,const uint8_t*data,uint8_t*out){
  for(int i=0;i<8;i++)rec[i]=0;
  s_wait=wait;s_other=other;s_fd=fd;s_nread=nread;s_sec=sec;s_usec=usec;s_pid=pid;s_data=data;
  hashtable_seed=cur;seed_initialized=(char)init;
  json_object_seed(seed);
  rec[0]=seed_initialized!=0;
  for(int i=0;i<8;i++)out[i]=rec[i];
  return hashtable_seed;
}
