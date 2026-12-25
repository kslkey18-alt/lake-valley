// written by native/shaders.mjs
#pragma once
enum{T_Alb,T_B,T_Bvh,T_C,T_D,T_Env,T_Ex,T_FA,T_FN,T_FSh,T_Fall,T_Flow,T_G0,T_G1,T_GA,T_GI0,T_GI1,T_GI2,T_GN,T_Grid,T_Hgt,T_HgtO,T_Hist,T_IA,T_IN,T_Inst,T_LA,T_LN,T_M0,T_M1,T_MS,T_Mir,T_Mnt,T_N3,T_Noise,T_Nrm,T_NrmO,T_PA,T_PN,T_Ref,T_Rf,T_SH,T_Sh,T_Sh2,T_Sign,T_SkyV,T_SunMap,T_TS,T_TSo,T_Trans,T_Vol,T_W,T_COUNT};
static const char*const texName[]={"tAlb","tB","tBvh","tC","tD","tEnv","tEx","tFA","tFN","tFSh","tFall","tFlow","tG0","tG1","tGA","tGI0","tGI1","tGI2","tGN","tGrid","tHgt","tHgtO","tHist","tIA","tIN","tInst","tLA","tLN","tM0","tM1","tMS","tMir","tMnt","tN3","tNoise","tNrm","tNrmO","tPA","tPN","tRef","tRf","tSH","tSh","tSh2","tSign","tSkyV","tSunMap","tTS","tTSo","tTrans","tVol","tW"};
enum{P_terrain,P_mesh,P_twig,P_imp,P_grass,P_groundBake,P_horizon,P_sunmap,P_shadow,P_sh,P_mir,P_refl,P_trans,P_ms,P_skyv,P_noise3,P_env,P_mnt,P_comp,P_taa,P_down,P_up,P_expo,P_final,P_probe,P_brook,P_fall,P_fallsh,P_dot,P_bird,P_part,P_sunmap_hw,P_shadow_hw,P_refl_hw,P_probe_hw,P_fallsh_hw,P_COUNT};
typedef struct{const char*name;unsigned vo,vn,fo,fn;int hw,big,push,ns;unsigned char s[20];}ProgInfo;
static const ProgInfo progInfo[]={
{"terrain",0,4304,4304,25612,0,0,16,10,{T_Flow,T_GA,T_GN,T_Hgt,T_HgtO,T_M0,T_M1,T_Noise,T_Nrm,T_NrmO}},
{"mesh",29916,7564,37480,38212,0,0,60,13,{T_FA,T_FN,T_Flow,T_GA,T_GN,T_Hgt,T_HgtO,T_LA,T_LN,T_Noise,T_PA,T_PN,T_Sign}},
{"twig",75692,8416,84108,38124,0,0,24,13,{T_FA,T_FN,T_Flow,T_GA,T_GN,T_Hgt,T_HgtO,T_LA,T_LN,T_Noise,T_PA,T_PN,T_Sign}},
{"imp",122232,5452,127684,13096,0,1,0,3,{T_IA,T_IN,T_Noise}},
{"grass",140780,12164,152944,2792,0,0,32,6,{T_Hgt,T_HgtO,T_M0,T_M1,T_Noise,T_Nrm}},
{"groundBake",155736,2164,157900,18624,0,0,0,7,{T_GA,T_GN,T_M0,T_M1,T_Noise,T_Nrm,T_NrmO}},
{"horizon",176524,1920,178444,2912,0,0,4,2,{T_Hgt,T_HgtO}},
{"sunmap",181356,2384,183740,22436,0,0,0,10,{T_Bvh,T_Grid,T_Hgt,T_HgtO,T_Inst,T_Noise,T_Ref,T_TS,T_TSo,T_Vol}},
{"shadow",206176,2672,208848,73356,0,0,16,14,{T_Bvh,T_D,T_G1,T_Grid,T_Hgt,T_HgtO,T_Hist,T_Inst,T_Noise,T_Ref,T_SunMap,T_TS,T_TSo,T_Vol}},
{"sh",282204,1840,284044,3648,0,0,0,2,{T_Env,T_Mnt}},
{"mir",287692,2048,289740,21116,0,0,0,6,{T_D,T_G1,T_Hgt,T_HgtO,T_Noise,T_W}},
{"refl",310856,2724,313580,85296,0,0,16,15,{T_Alb,T_Bvh,T_Env,T_Grid,T_Hgt,T_Inst,T_Mir,T_Mnt,T_Noise,T_Nrm,T_Ref,T_SH,T_SunMap,T_TS,T_Vol}},
{"trans",398876,1672,400548,3420,0,0,0,0,{0}},
{"ms",403968,1788,405756,5420,0,0,0,1,{T_Trans}},
{"skyv",411176,1840,413016,5956,0,0,0,2,{T_MS,T_Trans}},
{"noise3",418972,1752,420724,11044,0,0,4,0,{0}},
{"env",431768,2036,433804,19760,0,0,4,3,{T_N3,T_SkyV,T_Trans}},
{"mnt",453564,2100,455664,9488,0,0,0,7,{T_Hgt,T_HgtO,T_Noise,T_NrmO,T_SH,T_SkyV,T_TSo}},
{"comp",465152,2632,467784,90576,0,0,0,16,{T_D,T_Env,T_G0,T_G1,T_GI0,T_GI1,T_GI2,T_Hgt,T_Noise,T_Rf,T_SH,T_Sh,T_Sh2,T_SkyV,T_SunMap,T_W}},
{"taa",558360,1972,560332,10224,0,0,16,3,{T_C,T_D,T_Hist}},
{"down",570556,1868,572424,2448,0,0,16,1,{T_C}},
{"up",574872,1868,576740,2608,0,0,16,1,{T_C}},
{"expo",579348,1920,581268,2676,0,0,16,2,{T_C,T_Hist}},
{"final",583944,2128,586072,5552,0,0,48,3,{T_B,T_C,T_Ex}},
{"probe",591624,2724,594348,83608,0,0,8,14,{T_Alb,T_Bvh,T_Env,T_Grid,T_Hgt,T_Inst,T_Mnt,T_Noise,T_Nrm,T_Ref,T_SH,T_SunMap,T_TS,T_Vol}},
{"brook",677956,3640,681596,6664,0,0,16,2,{T_Flow,T_Noise}},
{"fall",688260,5852,694112,6208,0,0,48,5,{T_D,T_FSh,T_Fall,T_Noise,T_SH}},
{"fallsh",700320,2540,702860,22972,0,0,32,11,{T_Bvh,T_Fall,T_Grid,T_Hgt,T_HgtO,T_Inst,T_Noise,T_Ref,T_TS,T_TSo,T_Vol}},
{"dot",725832,6224,732056,2564,0,0,0,1,{T_Noise}},
{"bird",734620,3948,738568,2092,0,0,0,0,{0}},
{"part",740660,35272,775932,16588,0,0,48,11,{T_D,T_FSh,T_Fall,T_Flow,T_Hgt,T_HgtO,T_LA,T_LN,T_Noise,T_SH,T_SunMap}},
{"sunmap_hw",792520,2384,794904,14556,1,0,0,10,{T_Bvh,T_Grid,T_Hgt,T_HgtO,T_Inst,T_Noise,T_Ref,T_TS,T_TSo,T_Vol}},
{"shadow_hw",809460,2672,812132,49728,1,0,16,14,{T_Bvh,T_D,T_G1,T_Grid,T_Hgt,T_HgtO,T_Hist,T_Inst,T_Noise,T_Ref,T_SunMap,T_TS,T_TSo,T_Vol}},
{"refl_hw",861860,2724,864584,64184,1,0,16,15,{T_Alb,T_Bvh,T_Env,T_Grid,T_Hgt,T_Inst,T_Mir,T_Mnt,T_Noise,T_Nrm,T_Ref,T_SH,T_SunMap,T_TS,T_Vol}},
{"probe_hw",928768,2724,931492,62760,1,0,8,14,{T_Alb,T_Bvh,T_Env,T_Grid,T_Hgt,T_Inst,T_Mnt,T_Noise,T_Nrm,T_Ref,T_SH,T_SunMap,T_TS,T_Vol}},
{"fallsh_hw",994252,2540,996792,15072,1,0,32,11,{T_Bvh,T_Fall,T_Grid,T_Hgt,T_HgtO,T_Inst,T_Noise,T_Ref,T_TS,T_TSo,T_Vol}}};
// push terrain: uW@0
// push mesh: uC@0 uRock@16 uW@32 uTw@48 uFlex@56
// push twig: uW@0 uTw@16
// push grass: uG@0 uG2@16
// push horizon: uSize@0
// push shadow: uQ@0
// push refl: uQ@0
// push noise3: uZ@0
// push env: uSteps@0
// push taa: uO@0
// push down: uT@0
// push up: uT@0
// push expo: uT@0
// push final: uGr@0 uRot@16 uT@32
// push probe: uLayer@0 uRays@4
// push brook: uW@0
// push fall: uK@0 uP@16 uP2@32
// push fallsh: uP@0 uP2@16
// push part: uK@0 uP@16 uP2@32
// push shadow_hw: uQ@0
// push refl_hw: uQ@0
// push probe_hw: uLayer@0 uRays@4
// push fallsh_hw: uP@0 uP2@16
#define NFIELD 30
#define NLIGHT 8
enum{F_cam,F_sun,F_sunCol,F_res,F_jit,F_wind,F_wet,F_fog,F_trueSun,F_cloud,F_cloudOff,F_gi,F_season,F_moon,F_misc,F_misc2,F_amb,F_prevCam,F_roof,F_spare,F_boat,F_boat2,F_rp0,F_rp1,F_rp2,F_rp3,F_rp4,F_rp5,F_rp6,F_rp7};
