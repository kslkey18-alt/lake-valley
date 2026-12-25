#pragma once
#include "vk.h"
typedef struct{const unsigned char*p;size_t n;}Bytes;
typedef struct{Bytes terrain,water,models,twigs,volumes,place,native;const unsigned char*(*img)(void*ctx,int i);void*ctx;}Files; // img: one of 16 pictures as RGBA8, good until the next call: ground0..3_a ground0..3_n craft_a craft_n leaf_a leaf_n foliage_a foliage_n imp_a imp_n
typedef struct{float scale,mp;int sd;float ao,sh,sr;int rd;float rc,gr;int gp,st,env;float es,gd,gg,lod,tw;}Level;
typedef struct Lv Lv;
Lv*  lvNew(void);Vk*lvVk(Lv*L);
int  lvLoad(Lv*L,const Files*f,volatile float*progress);   // 1 = ready
void lvOutFormat(VkFormat f);
void lvWarm(Lv*L,int threads,volatile float*progress);
void lvResize(Lv*L,int ow,int oh,const Level*q);
int  lvFrame(Lv*L,const float*msg,int n,Tex*out,const float rot[4]);  // records a frame into v->cb; the caller submits
void lvForget(Lv*L);  // drop history
void lvFree(Lv*L);
