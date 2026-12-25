// Runs the page's own scripts (without its HTML) on the software GPU: loads data from disk, draws one view, saves a PNG.
import vm from 'vm';import {readFileSync,writeFileSync} from 'fs';import {createRequire} from 'module';import {WebGL2,readRGB} from './gl.mjs';import zlib from 'zlib';
const require=createRequire('/home/user/h/');const {createCanvas,loadImage}=require('@napi-rs/canvas');export const ROOT=new URL('../',import.meta.url).pathname;
export const FILES=['gl.js','glsl_common.js','glsl_geo.js','glsl_rt.js','glsl_water.js','glsl_sky.js','weather.js','world.js','render.js','extras.js'].filter(f=>{try{readFileSync(ROOT+'js/'+f);return true}catch{return false}});
export async function boot(w,h,{debug=false,files=FILES}={}){
  const win={};const ctx=vm.createContext({window:win,console,performance,Math,TextDecoder,Uint8Array,Uint16Array,Uint32Array,Int8Array,Int16Array,Int32Array,Float32Array,Float64Array,ArrayBuffer,DataView,JSON,Promise,setTimeout,Response,Blob,DecompressionStream,document:{createElement:()=>createCanvas(4,4)},
    fetch:async u=>{const b=readFileSync(ROOT+u);return {ok:true,arrayBuffer:async()=>b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength)}}});
  for(const f of files)vm.runInContext(readFileSync(ROOT+'js/'+f,'utf8'),ctx,{filename:f});const LV=win.LV;
  LV.decodeImage=async(u,t)=>{const im=await loadImage(Buffer.from(u));const c=createCanvas(im.width,im.height),x=c.getContext('2d');x.drawImage(im,0,0);const d=x.getImageData(0,0,im.width,im.height);return {width:im.width,height:im.height,data:new Uint8Array(d.data.buffer)}};
  LV.uploadPart=(g,im,y,w2,h2,fn)=>{const o=im.data.subarray(y*im.width*4,(y+h2)*im.width*4);fn({width:w2,height:h2,data:o})};
  const gl=new WebGL2(w,h,{debug});const R=new LV.GL(gl);return {LV,gl,R};}
export function png(buf,w,h,f){const c=createCanvas(w,h),x=c.getContext('2d'),d=x.createImageData(w,h);d.data.set(buf);x.putImageData(d,0,0);writeFileSync(f,c.toBuffer('image/png'));}
export const shot=(gl,f)=>{const w=gl.drawingBufferWidth,h=gl.drawingBufferHeight;png(readRGB(gl,w,h),w,h,f)};
