#pragma once
struct timespec{long tv_sec;long tv_nsec;};typedef int clockid_t;
#define CLOCK_REALTIME 0
#define CLOCK_MONOTONIC 1
int clock_gettime(clockid_t,struct timespec*);
