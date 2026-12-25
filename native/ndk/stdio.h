#pragma once
#include <stddef.h>
#include <stdarg.h>
typedef struct FILE FILE;FILE*fopen(const char*,const char*);size_t fread(void*,size_t,size_t,FILE*);size_t fwrite(const void*,size_t,size_t,FILE*);int fclose(FILE*);int remove(const char*);
