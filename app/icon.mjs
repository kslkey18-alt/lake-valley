// Draws the launcher icon: lake, peaks and a blossoming tree. Original artwork, plain shapes.
import {createRequire} from 'module';import {writeFileSync,mkdirSync} from 'fs';const {createCanvas}=createRequire('/home/user/h/')('@napi-rs/canvas');
const R=(s=>()=>{s=(s*48271)%2147483647;return s/2147483647;})(11);
const back=(x,S)=>{const k=S/108;x.save();x.scale(k,k);let g=x.createLinearGradient(0,0,0,70);g.addColorStop(0,'#3f74a8');g.addColorStop(.55,'#a9c4cf');g.addColorStop(1,'#f3d9b4');x.fillStyle=g;x.fillRect(0,0,108,108);
  x.fillStyle='#fff3d6';x.beginPath();x.arc(36,40,6.500,0,7);x.fill();
  const hill=(p,c)=>{x.fillStyle=c;x.beginPath();x.moveTo(p[0][0],p[0][1]);p.slice(1).forEach(q=>x.lineTo(q[0],q[1]));x.lineTo(108,72);x.lineTo(0,72);x.fill();};
  hill([[0,58],[14,46],[24,52],[38,33],[46,43],[53,37],[64,50],[78,28],[92,45],[108,36]],'#6f8494');x.fillStyle='#eef3f4';for(const [a,b,c] of [[38,33,5],[78,28,7],[53,37,3.5]]){x.beginPath();x.moveTo(a,b);x.lineTo(a-c*.8,b+c*1.15);x.lineTo(a-c*.2,b+c*.8);x.lineTo(a+c*.25,b+c*1.3);x.lineTo(a+c*.9,b+c*1.1);x.fill();}
  hill([[0,62],[16,55],[34,61],[52,56],[70,62],[88,54],[108,60]],'#3e6b58');hill([[0,68],[20,63],[44,67],[70,64],[108,68]],'#2c5445');
  g=x.createLinearGradient(0,68,0,108);g.addColorStop(0,'#8fb9bd');g.addColorStop(.35,'#3f7f8b');g.addColorStop(1,'#1c4a57');x.fillStyle=g;x.fillRect(0,68,108,40);x.fillStyle='rgba(255,243,214,.55)';for(let i=0;i<9;i++){const w=9-i*.7;x.fillRect(36-w/2+Math.sin(i*2)*1.2,70+i*2.7,w,.9);}x.restore();};
const front=(x,S)=>{const k=S/108;x.save();x.scale(k,k);x.fillStyle='#2f5a35';x.beginPath();x.moveTo(0,92);x.quadraticCurveTo(40,84,66,81);x.quadraticCurveTo(90,79,108,82);x.lineTo(108,108);x.lineTo(0,108);x.fill();x.fillStyle='#5f8f45';x.beginPath();x.moveTo(0,96);x.quadraticCurveTo(44,88,70,85);x.quadraticCurveTo(92,83,108,87);x.lineTo(108,108);x.lineTo(0,108);x.fill();
  x.strokeStyle='#4a3129';x.lineCap='round';const br=(a,b,c,d,w)=>{x.lineWidth=w;x.beginPath();x.moveTo(a,b);x.quadraticCurveTo((a+c)/2+1.5,(b+d)/2,c,d);x.stroke();};br(69,87,67,66,4.200);br(67.5,72,58,58,2.400);br(67,69,78,55,2.600);br(67,68,68,50,2.200);
  const P=[];for(let i=0;i<230;i++){const a=R()*6.283,r=Math.sqrt(R());let px=67+Math.cos(a)*r*19,py=51+Math.sin(a)*r*13.5;if(py>58)py-=(py-58)*.6;P.push([px,py]);}P.sort((a,b)=>b[1]-a[1]);for(const [a,b] of P){const l=1-(b-37)/28;x.fillStyle=`rgb(${Math.round(196+56*l)},${Math.round(120+88*l)},${Math.round(134+78*l)})`;x.beginPath();x.arc(a,b,2.1+R()*1.7,0,7);x.fill();}
  x.fillStyle='#fbdfe0';for(let i=0;i<16;i++){x.beginPath();x.arc(48+R()*40,78+R()*14,.55+R()*.4,0,7);x.fill();}x.restore();};
const out=(f,S,fn)=>{const c=createCanvas(S,S);fn(c.getContext('2d'));mkdirSync(f.replace(/\/[^/]*$/,''),{recursive:true});writeFileSync(f,c.toBuffer('image/png'));};const D=process.argv[2]||'app/res';
out(D+'/drawable-nodpi/icon_back.png',432,x=>back(x,432));out(D+'/drawable-nodpi/icon_front.png',432,x=>front(x,432));
for(const [n,s] of [['xhdpi',96],['xxhdpi',144],['xxxhdpi',192]])out(`${D}/mipmap-${n}/ic_launcher.png`,s,x=>{const z=s*108/76,o=(s-z)/2;x.beginPath();x.arc(s/2,s/2,s*.47,0,7);x.clip();x.translate(o,o);back(x,z);front(x,z);});
out('/tmp/icon.png',432,x=>{x.beginPath();x.arc(216,216,144,0,7);x.clip();back(x,432);front(x,432);});
