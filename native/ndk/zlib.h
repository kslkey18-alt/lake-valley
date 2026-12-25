#pragma once
// the part of zlib that unpacking needs
typedef struct{const unsigned char*next_in;unsigned avail_in;unsigned long total_in;unsigned char*next_out;unsigned avail_out;unsigned long total_out;const char*msg;void*state;void*(*zalloc)(void*,unsigned,unsigned);void(*zfree)(void*,void*);void*opaque;int data_type;unsigned long adler,reserved;}z_stream;typedef unsigned char Bytef;typedef unsigned uInt;typedef unsigned long uLong;
#define Z_OK 0
#define Z_STREAM_END 1
#define Z_FINISH 4
#define Z_BUF_ERROR (-5)
#define Z_NO_FLUSH 0
int inflateInit_(z_stream*,const char*,int);int inflate(z_stream*,int);int inflateEnd(z_stream*);
#define inflateInit(s) inflateInit_((s),"1.2.11",(int)sizeof(z_stream))
