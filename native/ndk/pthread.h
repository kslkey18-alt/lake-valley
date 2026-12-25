#pragma once
// sizes as in 64-bit Android's C library
#include <time.h>
typedef long pthread_t;typedef struct{int p[10];}pthread_mutex_t;typedef struct{int p[12];}pthread_cond_t;typedef struct pthread_attr_t pthread_attr_t;
#define PTHREAD_MUTEX_INITIALIZER {{0}}
#define PTHREAD_COND_INITIALIZER {{0}}
int pthread_create(pthread_t*,const pthread_attr_t*,void*(*)(void*),void*);int pthread_join(pthread_t,void**);int pthread_mutex_lock(pthread_mutex_t*);int pthread_mutex_unlock(pthread_mutex_t*);int pthread_cond_wait(pthread_cond_t*,pthread_mutex_t*);int pthread_cond_timedwait(pthread_cond_t*,pthread_mutex_t*,const struct timespec*);int pthread_cond_broadcast(pthread_cond_t*);
