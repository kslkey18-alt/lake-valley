// Ties the renderer to the phone: a window to draw into, a thread that draws, and a mailbox that holds the next frame's numbers.
#include "valley.h"
#include <jni.h>
#include <string.h>
#include <stdlib.h>
#include <pthread.h>
#include <time.h>
#ifdef __ANDROID__
#include <vulkan/vulkan_android.h>
struct ANativeWindow*ANativeWindow_fromSurface(JNIEnv*,jobject);void ANativeWindow_release(struct ANativeWindow*);
#endif
#define MAXIM 8
typedef struct{int w,h,off;Level q;}Size;
static struct{Lv*L;Vk*v;pthread_t th;int thOn;pthread_mutex_t m;pthread_cond_t c;int state,quit;volatile float pg;char why[200],cache[300];
  void*win;int winNew;VkSurfaceKHR sf;VkSwapchainKHR sc;Tex im[MAXIM];int nim;VkSemaphore got[FRAMES],done[MAXIM];int sw,sh;VkSurfaceTransformFlagBitsKHR tf;int stale;
  float*box,*cur;int cap,ccap,boxN,curN,full,busy;Size want,now;int sizeNew;Tex*off;Buf rb;int offN;int shown;double ms;}A={.m=PTHREAD_MUTEX_INITIALIZER,.c=PTHREAD_COND_INITIALIZER};
enum{NONE,LOADING,READY,FAILED,CLOSING};static int inLoad;
static void fail(const char*s){strncpy(A.why,s?s:"unknown",199);A.state=FAILED;LOG("stopped: %s",A.why);}
static void until(struct timespec*t,int ms){clock_gettime(CLOCK_REALTIME,t);t->tv_nsec+=(long)(ms%1000)*1000000;t->tv_sec+=ms/1000+t->tv_nsec/1000000000;t->tv_nsec%=1000000000;}
// ---- the window
static void dropChain(void){Vk*v=A.v;vkDeviceWaitIdle(v->dev);for(int i=0;i<A.nim;i++){vkDestroyImageView(v->dev,A.im[i].view,0);vkDestroySemaphore(v->dev,A.done[i],0);}A.nim=0;}
static void dropWindow(void){Vk*v=A.v;if(!A.sf)return;dropChain();if(A.sc)vkDestroySwapchainKHR(v->dev,A.sc,0);vkDestroySurfaceKHR(v->inst,A.sf,0);A.sc=0;A.sf=0;}
static int mkSurface(void*win){Vk*v=A.v;
#ifdef __ANDROID__
  VkAndroidSurfaceCreateInfoKHR ci={VK_STRUCTURE_TYPE_ANDROID_SURFACE_CREATE_INFO_KHR,0,0,win};PFN_vkCreateAndroidSurfaceKHR mk=(PFN_vkCreateAndroidSurfaceKHR)vkGetInstanceProcAddr(v->inst,"vkCreateAndroidSurfaceKHR");
#else
  (void)win;VkHeadlessSurfaceCreateInfoEXT ci={VK_STRUCTURE_TYPE_HEADLESS_SURFACE_CREATE_INFO_EXT,0,0};PFN_vkCreateHeadlessSurfaceEXT mk=(PFN_vkCreateHeadlessSurfaceEXT)vkGetInstanceProcAddr(v->inst,"vkCreateHeadlessSurfaceEXT");
#endif
  VkResult r=mk?mk(v->inst,&ci,0,&A.sf):VK_ERROR_INITIALIZATION_FAILED;if(r){LOG("surface %d",r);A.sf=0;return 0;}VkBool32 ok=0;vkGetPhysicalDeviceSurfaceSupportKHR(v->pd,v->fam,A.sf,&ok);if(!ok){vkDestroySurfaceKHR(v->inst,A.sf,0);A.sf=0;LOG("cannot show on this surface");return 0;}return 1;}
// pictures in the size the page asked for; the phone stretches them to the screen. A turned screen gets turned pictures, which saves the phone a copy.
static int mkChain(void){Vk*v=A.v;if(!A.sf||A.now.w<1)return 0;VkSurfaceCapabilitiesKHR c;if(vkGetPhysicalDeviceSurfaceCapabilitiesKHR(v->pd,A.sf,&c)<0)return 0;dropChain();
  VkSurfaceFormatKHR f[64];uint32_t nf=64;vkGetPhysicalDeviceSurfaceFormatsKHR(v->pd,A.sf,&nf,f);int k=-1;for(uint32_t i=0;i<nf;i++)if(f[i].format==VK_FORMAT_R8G8B8A8_UNORM&&f[i].colorSpace==VK_COLOR_SPACE_SRGB_NONLINEAR_KHR)k=i;if(k<0){LOG("no plain picture format for the window");return 0;}
  VkSurfaceTransformFlagBitsKHR t=c.currentTransform;if(t!=VK_SURFACE_TRANSFORM_ROTATE_90_BIT_KHR&&t!=VK_SURFACE_TRANSFORM_ROTATE_180_BIT_KHR&&t!=VK_SURFACE_TRANSFORM_ROTATE_270_BIT_KHR)t=VK_SURFACE_TRANSFORM_IDENTITY_BIT_KHR;if(!(c.supportedTransforms&t))t=c.currentTransform;int side=t==VK_SURFACE_TRANSFORM_ROTATE_90_BIT_KHR||t==VK_SURFACE_TRANSFORM_ROTATE_270_BIT_KHR;
  uint32_t w=side?A.now.h:A.now.w,h=side?A.now.w:A.now.h,n=c.minImageCount+1;if(n<3)n=3;if(c.maxImageCount&&n>c.maxImageCount)n=c.maxImageCount;if(w<c.minImageExtent.width)w=c.minImageExtent.width;if(h<c.minImageExtent.height)h=c.minImageExtent.height;if(w>c.maxImageExtent.width)w=c.maxImageExtent.width;if(h>c.maxImageExtent.height)h=c.maxImageExtent.height;
  VkCompositeAlphaFlagBitsKHR al=c.supportedCompositeAlpha&VK_COMPOSITE_ALPHA_OPAQUE_BIT_KHR?VK_COMPOSITE_ALPHA_OPAQUE_BIT_KHR:VK_COMPOSITE_ALPHA_INHERIT_BIT_KHR;VkSwapchainKHR old=A.sc;
  VkSwapchainCreateInfoKHR ci={VK_STRUCTURE_TYPE_SWAPCHAIN_CREATE_INFO_KHR,0,0,A.sf,n,f[k].format,f[k].colorSpace,{w,h},1,VK_IMAGE_USAGE_COLOR_ATTACHMENT_BIT,VK_SHARING_MODE_EXCLUSIVE,0,0,t,al,VK_PRESENT_MODE_FIFO_KHR,1,old};VkResult r=vkCreateSwapchainKHR(v->dev,&ci,0,&A.sc);if(old)vkDestroySwapchainKHR(v->dev,old,0);if(r){LOG("swapchain %d",r);A.sc=0;return 0;}
  VkImage im[MAXIM];uint32_t m=MAXIM;r=vkGetSwapchainImagesKHR(v->dev,A.sc,&m,im);if(r){LOG("too many window pictures");return 0;}A.nim=m;A.sw=w;A.sh=h;A.tf=t;A.stale=0;
  for(uint32_t i=0;i<m;i++){VkImageViewCreateInfo vi={VK_STRUCTURE_TYPE_IMAGE_VIEW_CREATE_INFO,0,0,im[i],VK_IMAGE_VIEW_TYPE_2D,f[k].format,{0},{1,0,1,0,1}};Tex*x=&A.im[i];memset(x,0,sizeof*x);x->im=im[i];x->w=w;x->h=h;x->lv=1;x->f=f[k].format;x->asp=VK_IMAGE_ASPECT_COLOR_BIT;vkCreateImageView(v->dev,&vi,0,&x->view);x->att=x->view;VkSemaphoreCreateInfo si={VK_STRUCTURE_TYPE_SEMAPHORE_CREATE_INFO,0,0};vkCreateSemaphore(v->dev,&si,0,&A.done[i]);}
  LOG("window %dx%d, %d pictures, turned %d",w,h,(int)m,(int)t);return 1;}
static const float*turn(VkSurfaceTransformFlagBitsKHR t){static const float R[4][4]={{1,0,0,-1},{0,1,1,0},{-1,0,0,1},{0,-1,-1,0}};return R[t==VK_SURFACE_TRANSFORM_ROTATE_90_BIT_KHR?1:t==VK_SURFACE_TRANSFORM_ROTATE_180_BIT_KHR?2:t==VK_SURFACE_TRANSFORM_ROTATE_270_BIT_KHR?3:0];}
// ---- one picture
static void draw(void){Vk*v=A.v;if(A.curN<24||A.now.w<1)return;if(A.now.off){if(!A.off)return;static const float up[4]={1,0,0,-1};vkBegin(v);lvFrame(A.L,A.cur,A.curN,A.off,up);vkSubmit(v,0,0);A.offN++;return;}
  if(!A.sf)return;for(int go=0;go<2;go++){if((!A.nim||A.stale)&&!mkChain())return;vkBegin(v);if(v->lost)return;uint32_t i=0;VkResult r=vkAcquireNextImageKHR(v->dev,A.sc,2000000000ull,A.got[v->fi],0,&i);if(r==VK_ERROR_OUT_OF_DATE_KHR||r==VK_TIMEOUT||r==VK_NOT_READY){vkSubmitWait(v);A.stale=1;continue;}if(r<0){vkSubmitWait(v);LOG("acquire %d",r);if(r==VK_ERROR_DEVICE_LOST)v->lost=1;else A.stale=1;return;}
    Tex*t=&A.im[i];t->cur=VK_IMAGE_LAYOUT_UNDEFINED;t->st=VK_PIPELINE_STAGE_COLOR_ATTACHMENT_OUTPUT_BIT;t->ac=0;if(!lvFrame(A.L,A.cur,A.curN,t,turn(A.tf))){VkClearColorValue z={{0}};(void)z;}
    vkTo(v,t,VK_IMAGE_LAYOUT_PRESENT_SRC_KHR,VK_PIPELINE_STAGE_BOTTOM_OF_PIPE_BIT,0);vkSubmit(v,A.got[v->fi],A.done[i]);VkPresentInfoKHR p={VK_STRUCTURE_TYPE_PRESENT_INFO_KHR,0,1,&A.done[i],1,&A.sc,&i,0};VkResult q=vkQueuePresentKHR(v->q,&p);if(q==VK_ERROR_OUT_OF_DATE_KHR||q==VK_SUBOPTIMAL_KHR||r==VK_SUBOPTIMAL_KHR){VkSurfaceCapabilitiesKHR c;if(q==VK_ERROR_OUT_OF_DATE_KHR||vkGetPhysicalDeviceSurfaceCapabilitiesKHR(v->pd,A.sf,&c)<0||c.currentTransform!=A.tf)A.stale=1;}else if(q==VK_ERROR_DEVICE_LOST)v->lost=1;else if(q<0)A.stale=1;A.shown++;return;}}
static void resize(const Size*s){Vk*v=A.v;Size o=A.now;A.now=*s;lvResize(A.L,s->w,s->h,&s->q);if(A.off&&(!s->off||A.off->w!=s->w||A.off->h!=s->h)){vkTexFree(v,A.off);vkBufFree(v,&A.rb);A.off=0;}if(s->off&&!A.off){A.off=vkTex(v,s->w,s->h,0,0,VK_FORMAT_R8G8B8A8_UNORM,1,0,2);A.rb=vkBuf(v,(size_t)s->w*s->h*4,VK_BUFFER_USAGE_TRANSFER_DST_BIT,2);A.offN=0;}if(!s->off&&(o.w!=s->w||o.h!=s->h||o.off))A.stale=1;}
static void readBack(void){Vk*v=A.v;if(!A.off||!A.offN)return;Tex*o=A.off;vkBegin(v);vkTo(v,o,VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL,VK_PIPELINE_STAGE_TRANSFER_BIT,VK_ACCESS_TRANSFER_READ_BIT);VkBufferImageCopy bc={0,0,0,{1,0,0,1},{0,0,0},{o->w,o->h,1}};vkCmdCopyImageToBuffer(v->cb,o->im,VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL,A.rb.b,1,&bc);VkMemoryBarrier mb={VK_STRUCTURE_TYPE_MEMORY_BARRIER,0,VK_ACCESS_TRANSFER_WRITE_BIT,VK_ACCESS_HOST_READ_BIT};vkCmdPipelineBarrier(v->cb,VK_PIPELINE_STAGE_TRANSFER_BIT,VK_PIPELINE_STAGE_HOST_BIT,0,1,&mb,0,0,0,0);vkSubmitWait(v);}
static int photo; // 1 asked, 2 ready
static void*run(void*u){(void)u;pthread_mutex_lock(&A.m);for(;;){while(!A.quit&&!A.winNew&&!A.full&&photo!=1)pthread_cond_wait(&A.c,&A.m);if(A.quit)break;
    if(A.winNew){void*w=A.win;pthread_mutex_unlock(&A.m);dropWindow();int ok=w?mkSurface(w):1;if(ok&&w&&A.curN&&!A.now.off&&!A.v->lost)draw();pthread_mutex_lock(&A.m);A.winNew=0;pthread_cond_broadcast(&A.c);}
    if(A.full){float*t=A.cur;int c=A.ccap;A.cur=A.box;A.ccap=A.cap;A.curN=A.boxN;A.box=t;A.cap=c;A.full=0;Size s=A.want;int n=A.sizeNew;A.sizeNew=0;A.busy=1;pthread_cond_broadcast(&A.c);pthread_mutex_unlock(&A.m);if(n)resize(&s);draw();pthread_mutex_lock(&A.m);A.busy=0;A.ms=A.v->gpuMs;if(A.v->lost)fail("the graphics chip stopped answering");pthread_cond_broadcast(&A.c);if(A.state==FAILED)break;}
    if(photo==1){pthread_mutex_unlock(&A.m);readBack();pthread_mutex_lock(&A.m);photo=2;pthread_cond_broadcast(&A.c);}}
  A.thOn=2;pthread_cond_broadcast(&A.c);pthread_mutex_unlock(&A.m);dropWindow();return 0;}
// ---- what Java calls
#define J(t,n) JNIEXPORT t JNICALL Java_app_lakevalley_walk_Native_##n
typedef struct{JNIEnv*e;jclass k;jmethodID m;jobject last;}Pics;static const unsigned char*pic(void*x,int i){Pics*p=x;JNIEnv*e=p->e;if(p->last)(*e)->DeleteLocalRef(e,p->last);p->last=(*e)->CallStaticObjectMethod(e,p->k,p->m,i);if((*e)->ExceptionCheck(e)){(*e)->ExceptionClear(e);p->last=0;}return p->last?(*e)->GetDirectBufferAddress(e,p->last):0;}
static void readCache(void**p,size_t*n){*p=0;*n=0;FILE*f=A.cache[0]?fopen(A.cache,"rb"):0;if(!f)return;uint32_t h[3];if(fread(h,4,3,f)==3&&h[0]==0x31435056&&h[1]<(64u<<20)){char*d=malloc(h[1]+1);uint32_t s=0;if(d&&fread(d,1,h[1],f)==h[1]){for(uint32_t i=0;i<h[1];i++)s=s*31+(unsigned char)d[i];if(s==h[2]){*p=d;*n=h[1];d=0;}}free(d);}fclose(f);}
static void writeCache(void){Vk*v=A.v;size_t n=0;if(!A.cache[0]||vkGetPipelineCacheData(v->dev,v->pc,&n,0)||!n)return;char*d=malloc(n);if(d&&!vkGetPipelineCacheData(v->dev,v->pc,&n,d)){uint32_t h[3]={0x31435056,n,0};for(size_t i=0;i<n;i++)h[2]=h[2]*31+(unsigned char)d[i];FILE*f=fopen(A.cache,"wb");if(f){int ok=fwrite(h,4,3,f)==3&&fwrite(d,1,n,f)==n;if(fclose(f)||!ok)remove(A.cache);}}free(d);}
// "" when the phone can draw this way, else the reason why not
J(jstring,open)(JNIEnv*e,jclass k,jboolean hw,jstring cache){(void)k;if(A.state==READY||A.state==LOADING)return (*e)->NewStringUTF(e,"");if(A.L)return (*e)->NewStringUTF(e,"still closing");const char*s=cache?(*e)->GetStringUTFChars(e,cache,0):0;A.cache[0]=0;if(s){strncpy(A.cache,s,299);(*e)->ReleaseStringUTFChars(e,cache,s);}
#ifdef __ANDROID__
  const char*ex[]={"VK_KHR_surface","VK_KHR_android_surface"};
#else
  const char*ex[]={"VK_KHR_surface","VK_EXT_headless_surface"};
#endif
  A.why[0]=0;A.L=lvNew();A.v=lvVk(A.L);
#ifndef CHECK
#define CHECK 0
#endif
  if(!vkOpen(A.v,ex,2,1,CHECK,hw)){strncpy(A.why,A.v->fail?A.v->fail:"cannot open",199);lvFree(A.L);A.L=0;A.v=0;A.state=NONE;return (*e)->NewStringUTF(e,A.why);}A.state=LOADING;A.pg=0;return (*e)->NewStringUTF(e,"");}
// files: terrain water models twigs volumes place native shaders, as direct buffers; pictures come one by one from Native.picture(i)
static jboolean load(JNIEnv*e,jclass k,jobjectArray a,int threads){Vk*v=A.v;Bytes b[8]={{0}};for(int i=0;i<8;i++){jobject o=(*e)->GetObjectArrayElement(e,a,i);b[i].p=o?(*e)->GetDirectBufferAddress(e,o):0;b[i].n=o?(size_t)(*e)->GetDirectBufferCapacity(e,o):0;if(!b[i].p){fail("a file is missing");return 0;}}
  void*cd;size_t cn;readCache(&cd,&cn);int ok=vkPrograms(v,b[7].p,b[7].n,cd,cn);free(cd);Pics pc={e,k,(*e)->GetStaticMethodID(e,k,"picture","(I)Ljava/nio/ByteBuffer;"),0};if(!pc.m){(*e)->ExceptionClear(e);fail("no picture reader");return 0;}Files f={b[0],b[1],b[2],b[3],b[4],b[5],b[6],pic,&pc};
  if(!ok||!lvLoad(A.L,&f,&A.pg)){fail(v->fail?v->fail:"loading failed");return 0;}lvWarm(A.L,threads,&A.pg);for(int i=0;i<v->npipe;i++)if(!v->pipes[i].p)v->errors++;if(v->errors){fail("a drawing step could not be prepared");return 0;}writeCache();
  VkSemaphoreCreateInfo si={VK_STRUCTURE_TYPE_SEMAPHORE_CREATE_INFO,0,0};for(int i=0;i<FRAMES;i++)vkCreateSemaphore(v->dev,&si,0,&A.got[i]);pthread_mutex_lock(&A.m);A.quit=0;A.thOn=1;A.shown=0;A.winNew=A.win!=0;A.state=READY;if(pthread_create(&A.th,0,run,0)){A.thOn=0;fail("no thread");}pthread_mutex_unlock(&A.m);return A.state==READY;}
J(jboolean,load)(JNIEnv*e,jclass k,jobjectArray a,jint threads){pthread_mutex_lock(&A.m);int go=A.state==LOADING&&!inLoad;if(go)inLoad=1;pthread_mutex_unlock(&A.m);if(!go)return A.state==READY;jboolean r=load(e,k,a,threads);pthread_mutex_lock(&A.m);inLoad=0;pthread_cond_broadcast(&A.c);pthread_mutex_unlock(&A.m);return r;}
J(jfloat,progress)(JNIEnv*e,jclass k){(void)e;(void)k;return A.pg;}
J(jint,state)(JNIEnv*e,jclass k){(void)e;(void)k;return A.state;}
J(jint,shown)(JNIEnv*e,jclass k){(void)e;(void)k;return A.shown;}
J(jstring,reason)(JNIEnv*e,jclass k){(void)k;return (*e)->NewStringUTF(e,A.why);}
J(jstring,name)(JNIEnv*e,jclass k){(void)k;char s[260]={0};if(A.v){s[0]=A.v->hw?'1':'0';strncpy(s+1,A.v->name,250);for(char*p=s;*p;p++)if((unsigned char)*p>126||*p<32)*p='?';}return (*e)->NewStringUTF(e,s);}
// a window came, changed (same object: draw again) or went away (null: returns once nothing uses it any more)
J(void,surface)(JNIEnv*e,jclass k,jobject s){(void)k;void*w=0;
#ifdef __ANDROID__
  if(s)w=ANativeWindow_fromSurface(e,s);
#else
  (void)e;w=s?&A:0;
#endif
  pthread_mutex_lock(&A.m);void*old=A.win;A.win=w;if(A.thOn==1){A.winNew=1;pthread_cond_broadcast(&A.c);while(A.winNew&&A.thOn==1)pthread_cond_wait(&A.c,&A.m);}pthread_mutex_unlock(&A.m);
#ifdef __ANDROID__
  if(old)ANativeWindow_release(old);
#else
  (void)old;
#endif
}
static int b64(const char*s,int n,unsigned char*o){static signed char T[256];if(!T['B']){memset(T,-1,256);const char*a="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";for(int i=0;i<64;i++)T[(unsigned char)a[i]]=i;}int k=0;for(int i=0;i+3<n;i+=4){int a=T[(unsigned char)s[i]],b=T[(unsigned char)s[i+1]],c=T[(unsigned char)s[i+2]],d=T[(unsigned char)s[i+3]];if((a|b)<0)return -1;o[k++]=a<<2|b>>4;if(c<0)break;o[k++]=b<<4|c>>2;if(d<0)break;o[k++]=c<<6|d;}return k;}
J(void,size)(JNIEnv*e,jclass k,jint w,jint h,jboolean off,jfloatArray l){(void)k;float q[17];if((*e)->GetArrayLength(e,l)<17)return;(*e)->GetFloatArrayRegion(e,l,0,17,q);Size s={w,h,off,{q[0],q[1],q[2],q[3],q[4],q[5],q[6],q[7],q[8],q[9],q[10],q[11],q[12],q[13],q[14],q[15],q[16]}};pthread_mutex_lock(&A.m);A.want=s;A.sizeNew=1;pthread_mutex_unlock(&A.m);}
// hands over the next frame; waits while the one before has not been taken yet. Answers the milliseconds the last picture took, or -1 when drawing has stopped
J(jfloat,frame)(JNIEnv*e,jclass k,jstring t){(void)k;if(A.state!=READY)return -1;int n=(*e)->GetStringUTFLength(e,t);const char*s=(*e)->GetStringUTFChars(e,t,0);pthread_mutex_lock(&A.m);struct timespec z;until(&z,1000);while(A.full&&A.state==READY)if(pthread_cond_timedwait(&A.c,&A.m,&z))break;
  if(A.state!=READY){pthread_mutex_unlock(&A.m);(*e)->ReleaseStringUTFChars(e,t,s);return -1;}if(A.cap<n){free(A.box);A.box=malloc(n+4096);A.cap=n+4096;}int b=b64(s,n,(unsigned char*)A.box);if(b>=96){A.boxN=b/4;A.full=1;pthread_cond_broadcast(&A.c);}float r=A.state==READY?(float)A.ms:-1;pthread_mutex_unlock(&A.m);(*e)->ReleaseStringUTFChars(e,t,s);return r;}
// the still picture as RGBA rows from the top, once everything handed over has been drawn
J(jobject,still)(JNIEnv*e,jclass k){(void)k;pthread_mutex_lock(&A.m);while((A.full||A.busy)&&A.state==READY)pthread_cond_wait(&A.c,&A.m);jobject o=0;if(A.state==READY&&A.off){photo=1;pthread_cond_broadcast(&A.c);while(photo==1&&A.thOn==1)pthread_cond_wait(&A.c,&A.m);photo=0;o=(*e)->NewDirectByteBuffer(e,A.rb.p,(jlong)A.now.w*A.now.h*4);}pthread_mutex_unlock(&A.m);return o;}
J(void,close)(JNIEnv*e,jclass k){(void)e;(void)k;pthread_mutex_lock(&A.m);while(inLoad)pthread_cond_wait(&A.c,&A.m);if(!A.L||A.state==CLOSING){pthread_mutex_unlock(&A.m);return;}A.state=CLOSING;A.quit=1;pthread_cond_broadcast(&A.c);pthread_mutex_unlock(&A.m);if(A.thOn){pthread_join(A.th,0);A.thOn=0;}Vk*v=A.v;if(v->dev){vkDeviceWaitIdle(v->dev);for(int i=0;i<FRAMES;i++)if(A.got[i]){vkDestroySemaphore(v->dev,A.got[i],0);A.got[i]=0;}if(A.off)vkTexFree(v,A.off);vkBufFree(v,&A.rb);A.off=0;}lvFree(A.L);pthread_mutex_lock(&A.m);A.L=0;A.v=0;free(A.box);free(A.cur);A.box=A.cur=0;A.cap=A.ccap=A.curN=A.boxN=A.full=A.busy=A.sizeNew=A.winNew=A.stale=0;memset(&A.now,0,sizeof A.now);A.state=NONE;A.quit=0;A.pg=0;pthread_mutex_unlock(&A.m);}
