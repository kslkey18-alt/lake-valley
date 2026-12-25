// Small Vulkan layer: textures that remember their layout, a per-frame ring for changing data, pipelines looked up by what they draw.
#pragma once
#include <vulkan/vulkan.h>
#include <stdint.h>
#include <stddef.h>
#include "shaders.h"
#ifdef __ANDROID__
#include <android/log.h>
#define LOG(...) __android_log_print(4,"valley",__VA_ARGS__)
#else
#include <stdio.h>
#define LOG(...) (fprintf(stderr,__VA_ARGS__),fputc('\n',stderr))
#endif
enum{ REPEAT=1, NEAREST=2, REPEAT_X=4, ANISO=8, REPEAT_XY=16 };
typedef struct Tex{VkImage im;VkDeviceMemory mem;VkImageView view,att,lay[4];VkFormat f;VkImageAspectFlags asp;int w,h,d,lv,three,arr;VkImageLayout cur;VkSampler smp;VkPipelineStageFlags st;VkAccessFlags ac;}Tex;
typedef struct Buf{VkBuffer b;VkDeviceMemory mem;void*p;VkDeviceSize n;VkDeviceAddress a;}Buf;
enum{ B_NONE, B_ALPHA, B_OVER }; // no blending, constant factor, premultiplied over
enum{ V_NONE, V_MESH, V_TERR, V_IMP, V_GRASS, V_BROOK, V_TWIG, V_FALL, V_DOT, V_BIRD, V_PROBE };
typedef struct Pipe{int prog,topo,blend,depth,cull,vtx,nc;VkFormat col[3],dep;VkPipeline p;}Pipe;
typedef struct Ref{VkBuffer b;VkDeviceSize o;void*p;}Ref;
#define FRAMES 2
#define RING (24u<<20)
typedef struct Vk{
  VkInstance inst;VkPhysicalDevice pd;VkDevice dev;VkQueue q;uint32_t fam;VkPhysicalDeviceMemoryProperties mp;VkPhysicalDeviceProperties pr;char name[256];
  int hw,blitR11;float tsPeriod;int tsOK;const char*fail;
  PFN_vkCmdBeginRenderingKHR beginR;PFN_vkCmdEndRenderingKHR endR;PFN_vkCreateAccelerationStructureKHR mkAS;PFN_vkDestroyAccelerationStructureKHR rmAS;PFN_vkCmdBuildAccelerationStructuresKHR buildAS;PFN_vkGetAccelerationStructureBuildSizesKHR sizeAS;PFN_vkGetAccelerationStructureDeviceAddressKHR addrAS;PFN_vkGetBufferDeviceAddressKHR addrB;
  VkShaderModule vs[P_COUNT],fs[P_COUNT];VkDescriptorSetLayout set0,set1[P_COUNT];VkPipelineLayout pl[P_COUNT];VkPipelineCache pc;Pipe pipes[96];int npipe;
  VkSampler smp[32];int smpKey[32],nsmp;
  VkCommandPool cp;VkCommandBuffer cb;int fi;VkCommandBuffer cbs[FRAMES*2];VkFence fence[FRAMES];VkDescriptorPool dp[FRAMES];VkDescriptorSet s0[FRAMES];Buf ring[FRAMES];VkDeviceSize ro;VkQueryPool qp;int qpUsed[FRAMES];double gpuMs;
  Buf big;uint32_t frameOff;VkAccelerationStructureKHR tlas;Tex*t[T_COUNT];int cur;int bound0;
  Tex*att[4];int natt;int errors,lost;
}Vk;
int  vkOpen(Vk*v,const char*const*instExt,int nInst,int swap,int validate,int wantHW);
int  vkPrograms(Vk*v,const unsigned char*spv,size_t n,const void*cache,size_t ncache);
void vkClose(Vk*v);
Buf  vkBuf(Vk*v,VkDeviceSize n,VkBufferUsageFlags u,int host);void vkBufFree(Vk*v,Buf*b);
Tex* vkTex(Vk*v,int w,int h,int d,int arr,VkFormat f,int lv,int flags,int target);void vkTexFree(Vk*v,Tex*t);
void vkUpload(Vk*v,Tex*t,const void*data,size_t n);void vkBufUpload(Vk*v,Buf*b,const void*data,size_t n);
void vkLayers(Vk*v,Tex*t,int first,int n,const void*data,size_t bytes);void vkPassKeep(Vk*v,Tex*col,Tex*dep);
void vkMips(Vk*v,Tex*t);void vkTo(Vk*v,Tex*t,VkImageLayout l,VkPipelineStageFlags s,VkAccessFlags a);void vkRead(Vk*v,Tex*t);
Ref  vkRing(Vk*v,VkDeviceSize n,VkDeviceSize al);
void vkBegin(Vk*v);void vkSubmitWait(Vk*v);int vkSubmit(Vk*v,VkSemaphore wait,VkSemaphore sig);void vkSplit(Vk*v);
Pipe*vkPipe(Vk*v,int prog,int topo,int blend,int depth,int cull,int vtx,int nc,const VkFormat*col,VkFormat dep);
enum{ L_DROP, L_CLEAR, L_KEEP };
void vkPass(Vk*v,Tex**col,int nc,int slice,Tex*depth,int load,const int*rect);void vkEnd(Vk*v);
void vkUse(Vk*v,Pipe*p,const void*push);
extern VkFormat const FMT_SW;
