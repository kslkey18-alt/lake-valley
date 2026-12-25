// A Vulkan that says yes to everything and draws nothing: lets the phone's own library run on an emulated ARM processor.
#define VK_USE_PLATFORM_ANDROID_KHR
#include <vulkan/vulkan.h>
#include <vulkan/vulkan_android.h>
#include <stdlib.h>
#include <string.h>
#include <stdio.h>
#include "names.h"
static unsigned long H=0x1000;static long calls;long nullDraws,nullPresents,nullSubmits;
static long nop(void){calls++;return 0;}
#define MK(n,I,O) VkResult n(VkDevice d,const I*i,const VkAllocationCallbacks*a,O*o){(void)d;(void)i;(void)a;*o=(O)(H+=16);return 0;}
MK(vkCreateFence,VkFenceCreateInfo,VkFence)MK(vkCreateSemaphore,VkSemaphoreCreateInfo,VkSemaphore)MK(vkCreateCommandPool,VkCommandPoolCreateInfo,VkCommandPool)MK(vkCreateDescriptorPool,VkDescriptorPoolCreateInfo,VkDescriptorPool)MK(vkCreateDescriptorSetLayout,VkDescriptorSetLayoutCreateInfo,VkDescriptorSetLayout)MK(vkCreatePipelineLayout,VkPipelineLayoutCreateInfo,VkPipelineLayout)MK(vkCreatePipelineCache,VkPipelineCacheCreateInfo,VkPipelineCache)MK(vkCreateQueryPool,VkQueryPoolCreateInfo,VkQueryPool)MK(vkCreateSampler,VkSamplerCreateInfo,VkSampler)MK(vkCreateImageView,VkImageViewCreateInfo,VkImageView)MK(vkCreateSwapchainKHR,VkSwapchainCreateInfoKHR,VkSwapchainKHR)
VkResult vkCreateShaderModule(VkDevice d,const VkShaderModuleCreateInfo*i,const VkAllocationCallbacks*a,VkShaderModule*o){(void)d;(void)a;if(*i->pCode!=0x07230203){puts("FAIL not a shader");exit(1);}*o=(VkShaderModule)(H+=16);return 0;}
typedef struct{size_t n;}Box;
VkResult vkCreateBuffer(VkDevice d,const VkBufferCreateInfo*i,const VkAllocationCallbacks*a,VkBuffer*o){(void)d;(void)a;Box*b=malloc(sizeof*b);b->n=i->size;*o=(VkBuffer)b;return 0;}
void vkDestroyBuffer(VkDevice d,VkBuffer b,const VkAllocationCallbacks*a){(void)d;(void)a;free((void*)b);}
VkResult vkCreateImage(VkDevice d,const VkImageCreateInfo*i,const VkAllocationCallbacks*a,VkImage*o){(void)d;(void)a;if(!i->extent.width||!i->extent.height||!i->extent.depth){puts("FAIL empty picture");exit(1);}*o=(VkImage)(H+=16);return 0;}
void vkGetBufferMemoryRequirements(VkDevice d,VkBuffer b,VkMemoryRequirements*r){(void)d;r->size=((Box*)b)->n;r->alignment=256;r->memoryTypeBits=1;}
void vkGetImageMemoryRequirements(VkDevice d,VkImage b,VkMemoryRequirements*r){(void)d;(void)b;r->size=4096;r->alignment=4096;r->memoryTypeBits=1;}
typedef struct{void*p;size_t n;}Mem;VkResult vkAllocateMemory(VkDevice d,const VkMemoryAllocateInfo*i,const VkAllocationCallbacks*a,VkDeviceMemory*o){(void)d;(void)a;Mem*m=calloc(1,sizeof*m);m->n=i->allocationSize;*o=(VkDeviceMemory)m;return 0;}
void vkFreeMemory(VkDevice d,VkDeviceMemory o,const VkAllocationCallbacks*a){(void)d;(void)a;Mem*m=(Mem*)o;if(m){free(m->p);free(m);}}
VkResult vkMapMemory(VkDevice d,VkDeviceMemory o,VkDeviceSize x,VkDeviceSize n,VkMemoryMapFlags f,void**p){(void)d;(void)x;(void)n;(void)f;Mem*m=(Mem*)o;*p=m->p=aligned_alloc(256,(m->n+255)/256*256);return 0;}
VkResult vkCreateInstance(const VkInstanceCreateInfo*i,const VkAllocationCallbacks*a,VkInstance*o){(void)a;for(unsigned k=0;k<i->enabledExtensionCount;k++)printf("     asks for %s\n",i->ppEnabledExtensionNames[k]);*o=(VkInstance)(H+=16);return 0;}
VkResult vkCreateDevice(VkPhysicalDevice p,const VkDeviceCreateInfo*i,const VkAllocationCallbacks*a,VkDevice*o){(void)p;(void)a;for(unsigned k=0;k<i->enabledExtensionCount;k++)printf("     asks for %s\n",i->ppEnabledExtensionNames[k]);*o=(VkDevice)(H+=16);return 0;}
VkResult vkEnumeratePhysicalDevices(VkInstance i,uint32_t*n,VkPhysicalDevice*p){(void)i;*n=1;if(p)*p=(VkPhysicalDevice)0x77;return 0;}
void vkGetPhysicalDeviceProperties(VkPhysicalDevice p,VkPhysicalDeviceProperties*o){(void)p;memset(o,0,sizeof*o);o->apiVersion=VK_MAKE_API_VERSION(0,1,4,295);strcpy(o->deviceName,"null");o->limits.timestampPeriod=52.08f;o->limits.minUniformBufferOffsetAlignment=64;o->limits.maxSamplerAnisotropy=16;}
void vkGetPhysicalDeviceProperties2(VkPhysicalDevice p,VkPhysicalDeviceProperties2*o){vkGetPhysicalDeviceProperties(p,&o->properties);VkPhysicalDeviceAccelerationStructurePropertiesKHR*a=o->pNext;if(a)a->minAccelerationStructureScratchOffsetAlignment=64;}
void vkGetPhysicalDeviceMemoryProperties(VkPhysicalDevice p,VkPhysicalDeviceMemoryProperties*o){(void)p;memset(o,0,sizeof*o);o->memoryTypeCount=1;o->memoryTypes[0].propertyFlags=15;o->memoryHeapCount=1;}
void vkGetPhysicalDeviceQueueFamilyProperties(VkPhysicalDevice p,uint32_t*n,VkQueueFamilyProperties*q){(void)p;*n=1;if(q){memset(q,0,sizeof*q);q->queueFlags=7;q->queueCount=1;q->timestampValidBits=48;}}
VkResult vkEnumerateDeviceExtensionProperties(VkPhysicalDevice p,const char*l,uint32_t*n,VkExtensionProperties*o){(void)p;(void)l;static const char*E[]={"VK_KHR_swapchain","VK_KHR_ray_query","VK_KHR_acceleration_structure","VK_KHR_deferred_host_operations"};if(o)for(int i=0;i<4;i++)strcpy(o[i].extensionName,E[i]);*n=4;return 0;}
void vkGetPhysicalDeviceFeatures2(VkPhysicalDevice p,VkPhysicalDeviceFeatures2*f){(void)p;f->features.samplerAnisotropy=1;for(VkBaseOutStructure*b=f->pNext;b;b=b->pNext){if(b->sType==VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_RAY_QUERY_FEATURES_KHR)((VkPhysicalDeviceRayQueryFeaturesKHR*)b)->rayQuery=1;if(b->sType==VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_ACCELERATION_STRUCTURE_FEATURES_KHR)((VkPhysicalDeviceAccelerationStructureFeaturesKHR*)b)->accelerationStructure=1;if(b->sType==VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_BUFFER_DEVICE_ADDRESS_FEATURES)((VkPhysicalDeviceBufferDeviceAddressFeatures*)b)->bufferDeviceAddress=1;if(b->sType==VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_DYNAMIC_RENDERING_FEATURES)((VkPhysicalDeviceDynamicRenderingFeatures*)b)->dynamicRendering=1;}}
void vkGetPhysicalDeviceFormatProperties(VkPhysicalDevice p,VkFormat f,VkFormatProperties*o){(void)p;(void)f;memset(o,255,sizeof*o);}
void vkGetDeviceQueue(VkDevice d,uint32_t f,uint32_t i,VkQueue*q){(void)d;(void)f;(void)i;*q=(VkQueue)0x99;}
VkResult vkAllocateCommandBuffers(VkDevice d,const VkCommandBufferAllocateInfo*i,VkCommandBuffer*o){(void)d;for(unsigned k=0;k<i->commandBufferCount;k++)o[k]=(VkCommandBuffer)(H+=16);return 0;}
VkResult vkAllocateDescriptorSets(VkDevice d,const VkDescriptorSetAllocateInfo*i,VkDescriptorSet*o){(void)d;for(unsigned k=0;k<i->descriptorSetCount;k++)o[k]=(VkDescriptorSet)(H+=16);return 0;}
VkResult vkCreateGraphicsPipelines(VkDevice d,VkPipelineCache c,uint32_t n,const VkGraphicsPipelineCreateInfo*i,const VkAllocationCallbacks*a,VkPipeline*o){(void)d;(void)c;(void)i;(void)a;for(unsigned k=0;k<n;k++)o[k]=(VkPipeline)__atomic_add_fetch(&H,16,0);return 0;}
VkResult vkGetPipelineCacheData(VkDevice d,VkPipelineCache c,size_t*n,void*p){(void)d;(void)c;if(p)memset(p,7,*n);else *n=4000;return 0;}
VkResult vkGetQueryPoolResults(VkDevice d,VkQueryPool q,uint32_t a,uint32_t b,size_t n,void*p,VkDeviceSize s,VkQueryResultFlags f){(void)d;(void)q;(void)a;(void)b;(void)n;(void)s;(void)f;((uint64_t*)p)[0]=100;((uint64_t*)p)[1]=192000;return 0;}
VkResult vkGetPhysicalDeviceSurfaceSupportKHR(VkPhysicalDevice p,uint32_t f,VkSurfaceKHR s,VkBool32*o){(void)p;(void)f;(void)s;*o=1;return 0;}
int nullTurn=1;VkResult vkGetPhysicalDeviceSurfaceCapabilitiesKHR(VkPhysicalDevice p,VkSurfaceKHR s,VkSurfaceCapabilitiesKHR*c){(void)p;(void)s;*c=(VkSurfaceCapabilitiesKHR){2,64,{1440,3120},{1,1},{4096,4096},1,0x1ff,nullTurn,1,0x1f};return 0;}
VkResult vkGetPhysicalDeviceSurfaceFormatsKHR(VkPhysicalDevice p,VkSurfaceKHR s,uint32_t*n,VkSurfaceFormatKHR*f){(void)p;(void)s;*n=2;f[0].format=VK_FORMAT_R8G8B8A8_UNORM;f[0].colorSpace=0;f[1].format=VK_FORMAT_R8G8B8A8_SRGB;f[1].colorSpace=0;return 0;}
VkResult vkGetSwapchainImagesKHR(VkDevice d,VkSwapchainKHR s,uint32_t*n,VkImage*im){(void)d;(void)s;*n=3;for(int i=0;i<3;i++)im[i]=(VkImage)(H+=16);return 0;}
VkResult vkAcquireNextImageKHR(VkDevice d,VkSwapchainKHR s,uint64_t t,VkSemaphore m,VkFence f,uint32_t*i){(void)d;(void)s;(void)t;(void)m;(void)f;static int k;*i=k++%3;return 0;}
VkResult vkQueuePresentKHR(VkQueue q,const VkPresentInfoKHR*p){(void)q;(void)p;nullPresents++;return 0;}
VkResult vkQueueSubmit(VkQueue q,uint32_t n,const VkSubmitInfo*s,VkFence f){(void)q;(void)n;(void)s;(void)f;nullSubmits++;return 0;}
void vkCmdDrawIndexed(VkCommandBuffer c,uint32_t a,uint32_t b,uint32_t d,int32_t e,uint32_t f){(void)c;(void)d;(void)e;(void)f;if(!a||!b){puts("FAIL empty draw");}nullDraws++;}
static VkResult andro(VkInstance i,const VkAndroidSurfaceCreateInfoKHR*c,const void*a,VkSurfaceKHR*s){(void)i;(void)a;if(!c->window){puts("FAIL no window");exit(1);}*s=(VkSurfaceKHR)(H+=16);return 0;}
static VkResult ver(uint32_t*v){*v=VK_API_VERSION_1_3;return 0;}
static VkResult mkas(VkDevice d,const void*i,const void*a,VkAccelerationStructureKHR*o){(void)d;(void)i;(void)a;*o=(VkAccelerationStructureKHR)(H+=16);return 0;}
static void sizeas(VkDevice d,int t,const void*b,const uint32_t*n,VkAccelerationStructureBuildSizesInfoKHR*z){(void)d;(void)t;(void)b;(void)n;z->accelerationStructureSize=4096;z->buildScratchSize=4096;}
static VkDeviceAddress addr(void){return H+=65536;}
PFN_vkVoidFunction vkGetInstanceProcAddr(VkInstance i,const char*n){(void)i;if(!strcmp(n,"vkEnumerateInstanceVersion"))return (PFN_vkVoidFunction)ver;if(!strcmp(n,"vkCreateAndroidSurfaceKHR"))return (PFN_vkVoidFunction)andro;return (PFN_vkVoidFunction)nop;}
PFN_vkVoidFunction vkGetDeviceProcAddr(VkDevice d,const char*n){(void)d;if(!strcmp(n,"vkCreateAccelerationStructureKHR"))return (PFN_vkVoidFunction)mkas;if(!strcmp(n,"vkGetAccelerationStructureBuildSizesKHR"))return (PFN_vkVoidFunction)sizeas;if(strstr(n,"Address"))return (PFN_vkVoidFunction)addr;return (PFN_vkVoidFunction)nop;}
NOPS
