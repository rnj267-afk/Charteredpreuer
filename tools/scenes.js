// Animated scene library. Each scene draws one frame: S[type](g, s, t, T) where t = seconds since the scene began, s = scene data, T = theme.
const W=1080,H=1920,cl=x=>Math.max(0,Math.min(1,x)),out=x=>1-Math.pow(1-cl(x),4),io=x=>{x=cl(x);return x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2},
back=x=>{x=cl(x);const c=1.7;return Math.max(0,1+(c+1)*Math.pow(x-1,3)+c*Math.pow(x-1,2))},P=(t,a,d)=>out((t-a)/d);
const THEMES={
 night:{bg:'#0e1a40',fg:'#ffffff',a:'#ff7a3d',b:'#4fd1c5',c:'#24356f',font:'Poppins',wipe:'circle'},
 mint:{bg:'#cfeee0',fg:'#0c3b2e',a:'#f0503f',b:'#1f8a70',c:'#a5dcc6',font:'Poppins',wipe:'up'},
 violet:{bg:'#4a2ad4',fg:'#ffffff',a:'#ffe14d',b:'#ff8ad1',c:'#6a4df0',font:'Poppins',wipe:'left'},
 sky:{bg:'#bfe1ff',fg:'#0b2a4a',a:'#0b5fff',b:'#ffb200',c:'#97cbf7',font:'Poppins',wipe:'circle'},
 brick:{bg:'#7c2a1c',fg:'#fff1e4',a:'#ffc34d',b:'#f29268',c:'#983c2b',font:'Poppins',wipe:'left'},
 news:{bg:'#e9e9e6',fg:'#141414',a:'#c8102e',b:'#141414',c:'#d2d2cd',font:'Bitter, Poppins',wipe:'up'}};
let IM={};
const lum=h=>{const v=[1,3,5].map(i=>{const x=parseInt(h.slice(i,i+2),16)/255;return x<=.03928?x/12.92:Math.pow((x+.055)/1.055,2.4)});return .2126*v[0]+.7152*v[1]+.0722*v[2]},ink=(c,T)=>{const k=x=>{const a=lum(c),b=lum(x);return(Math.max(a,b)+.05)/(Math.min(a,b)+.05)};return k(T.bg)>k(T.fg)?T.bg:T.fg};
function font(g,px,w,T){g.font=`${w} ${px}px ${T.font}`}
function wrap(g,txt,mw){const o=[];for(const para of String(txt).split('\n')){let l='';for(const w of para.split(' ')){const n=l?l+' '+w:w;if(g.measureText(n).width>mw&&l){o.push(l);l=w}else l=n}o.push(l)}return o}
// Text block that rises word by word. Returns the bottom y. Text shrinks until it fits mw and max lines.
function words(g,txt,x,y,px,w,col,T,t,{mw=860,lh=1.22,max=4,gap=.07,align='left'}={}){
 let L;for(;;px-=4){font(g,px,w,T);L=wrap(g,txt,mw);if(px<36||(L.length<=max&&L.every(l=>g.measureText(l).width<=mw)))break}
 let k=0;g.textBaseline='alphabetic';g.textAlign='left';
 L.forEach((l,i)=>{let cx=align=='center'?x-g.measureText(l).width/2:x;for(const wd of l.split(' ')){const p=P(t,k++*gap,.45);g.save();g.globalAlpha*=p;g.fillStyle=col;g.fillText(wd,cx,y+px+i*px*lh+(1-p)*50);g.restore();cx+=g.measureText(wd+' ').width}});
 return y+px+(L.length-1)*px*lh+px*.3}
function rr(g,x,y,w,h,r,f){g.beginPath();g.roundRect(x,y,w,h,Math.min(r,Math.abs(w)/2,Math.abs(h)/2));g.fillStyle=f;g.fill()}
function brand(g,T,col){font(g,40,700,T);g.textAlign='left';g.fillStyle=col;g.globalAlpha=.85;g.fillText('Charteredpreneur',90,300);g.globalAlpha=1}
const rnd=i=>{const x=Math.sin(i*127.1+3.7)*43758.5;return x-Math.floor(x)};
function city(g,T,t,base,hmax,grow=1.4){for(let L=0;L<2;L++)for(let i=0;i<(L?9:12);i++){const w=L?150:110,x=-40+i*(L?132:98),h=hmax*(L?.35+.65*rnd(i+5):.6+.5*rnd(i+40)),p=back((t-.05*i-(L?.25:0))/grow),hh=h*p;
 g.fillStyle=L?T.b:T.c;g.fillRect(x,base-hh,w-14,hh+4);
 if(L){g.fillStyle=T.bg;for(let r=0;r<hh/62-1;r++)for(let c=0;c<3;c++){const on=rnd(i*31+r*7+c)>.45,b=P(t,1+rnd(i+r*3+c*11)*1.4,.3);g.globalAlpha=on?.35+.0*b:.18;g.fillStyle=on&&b>.5?T.a:T.bg;if(on&&b>.5)g.globalAlpha=1;g.fillRect(x+20+c*38,base-hh+26+r*62,20,30)}g.globalAlpha=1}}}
const S={
 // {num,suffix,prefix,text}: a huge number that counts up inside a ring
 counter(g,s,t,T){const p=io(t/1.5),cx=540,cy=880;g.lineWidth=34;g.strokeStyle=T.c;g.beginPath();g.arc(cx,cy,350,0,7);g.stroke();g.strokeStyle=T.a;g.lineCap='round';g.beginPath();g.arc(cx,cy,350,-1.57,-1.57+6.283*p*(s.part??1));g.stroke();
  for(let i=0;i<24;i++){const a=i/24*6.283+t*.15,r=430+18*Math.sin(t*2+i);g.fillStyle=i%3?T.c:T.b;g.beginPath();g.arc(cx+Math.cos(a)*r,cy+Math.sin(a)*r,i%3?7:12,0,7);g.fill()}
  font(g,300,700,T);g.textAlign='center';g.textBaseline='middle';g.fillStyle=T.fg;g.fillText((s.prefix||'')+Math.round(s.num*p)+(s.suffix||''),cx,cy+20);words(g,s.text,540,1370,84,700,T.fg,T,t-.5,{align:'center',mw:900,max:2})},
 // {text,sub}: big name over a city that grows
 city(g,s,t,T){const m=1-.04*Math.min(1,t/6);g.fillStyle=T.a;g.beginPath();g.arc(930,1050-250*P(t,0,1.6),105,0,7);g.fill();g.save();g.translate(540,1920);g.scale(1/m,1/m);g.translate(-540,-1920);city(g,T,t,1920,820);g.restore();const y=words(g,s.text,90,360,150,700,T.fg,T,t,{max:3,lh:1.08});if(s.sub)words(g,s.sub,90,y+24,60,500,T.a,T,t-(s.subAt??1),{max:2})},
 // {text,cards:[[big,small],...]}: certificates that drop in
 cards(g,s,t,T){words(g,s.text,90,360,96,700,T.fg,T,t,{max:2});s.cards.forEach((c,i)=>{const q=back((t-(s.at?.[i]??.5+i*.9))/.7);if(q<=0)return;g.save();g.translate(540,900+i*430);g.rotate((i%2?.035:-.04)*(2-q)+.006*Math.sin(t*1.5+i));g.scale(q,q);const cc=i%2?T.b:T.fg,ik=ink(cc,T);rr(g,-410,-175,820,350,28,cc);g.strokeStyle=ik;g.globalAlpha=.35;g.lineWidth=5;g.beginPath();g.roundRect(-385,-150,770,300,16);g.stroke();g.globalAlpha=1;
  g.fillStyle=ik;g.textAlign='left';g.textBaseline='alphabetic';let px=150;for(;;px-=6){font(g,px,700,T);if(g.measureText(c[0]).width<500||px<60)break}g.fillText(c[0],-340,20);let q2=44;for(;;q2-=2){font(g,q2,500,T);if(g.measureText(c[1]).width<520||q2<26)break}g.fillText(c[1],-340,92);
  g.beginPath();for(let k=0;k<24;k++){const r=k%2?62:74,a=k/24*6.283+t*.3;g.lineTo(290+Math.cos(a)*r,-10+Math.sin(a)*r)}g.closePath();g.fill();g.fillRect(262,40,22,80);g.fillRect(296,40,22,80);g.restore()})},
 // {text,from,to,prefix,suffix,l1,l2}: a line that shoots up with a live number
 growth(g,s,t,T){words(g,s.text,90,360,96,700,T.fg,T,t,{max:2});const p=io((t-.5)/(s.dur||2.6)),x0=110,x1=930,y0=1430,f=x=>y0-60-620*Math.pow(x,2.1);g.strokeStyle=T.c;g.lineWidth=3;for(let i=0;i<5;i++){g.beginPath();g.moveTo(90,y0-i*165);g.lineTo(990,y0-i*165);g.stroke()}
  g.beginPath();g.moveTo(x0,y0);for(let i=0;i<=60;i++){const x=i/60*p;g.lineTo(x0+(x1-x0)*x,f(x))}g.lineTo(x0+(x1-x0)*p,y0);g.closePath();g.fillStyle=T.b;g.globalAlpha=.35;g.fill();g.globalAlpha=1;
  g.beginPath();for(let i=0;i<=60;i++){const x=i/60*p;g.lineTo(x0+(x1-x0)*x,f(x))}g.strokeStyle=T.a;g.lineWidth=18;g.lineJoin=g.lineCap='round';g.stroke();const X=x0+(x1-x0)*p,Y=f(p);g.fillStyle=T.fg;g.beginPath();g.arc(X,Y,24+4*Math.sin(t*5),0,7);g.fill();
  const v=s.from+(s.to-s.from)*Math.pow(p,2.1),str=(s.prefix||'')+Math.round(v)+(s.suffix||'');font(g,150,700,T);const w=g.measureText(str).width;g.textAlign='left';g.textBaseline='alphabetic';g.fillStyle=T.fg;g.fillText(str,Math.max(90,Math.min(X-w-40,940-w)),Math.max(690,Y-50));font(g,44,500,T);g.fillText(s.l1||'',90,1500);g.textAlign='right';g.globalAlpha=P(t,2.4,.5);g.fillText(s.l2||'',990,1500);g.globalAlpha=1},
 // {num,text}: spinning dotted globe with pins
 globe(g,s,t,T){const cx=540,cy=900,R=370;g.fillStyle=T.c;g.beginPath();g.arc(cx,cy,R*back(t/.8),0,7);g.fill();if(t>.3){for(let i=0;i<620;i++){const y=1-2*(i+.5)/620,r=Math.sqrt(1-y*y),a=i*2.39996+t*.55,x=Math.cos(a)*r,z=Math.sin(a)*r;if(z<0)continue;const la=Math.sin(i*2.39996*3+y*5)+Math.cos(y*7+i*2.39996*2);g.globalAlpha=(.25+.75*z)*P(t,.3,.6);g.fillStyle=la>.1?T.b:T.bg;g.beginPath();g.arc(cx+x*R,cy+y*R,la>.1?10:4,0,7);g.fill()}g.globalAlpha=1;
  for(let i=0;i<14;i++){const y=-.7+1.4*rnd(i+3),r=Math.sqrt(1-y*y),a=rnd(i+60)*6.283+t*.55,z=Math.sin(a)*r,q=back((t-.6-i*.1)/.4);if(z<.1||q<=0)continue;const X=cx+Math.cos(a)*r*R,Y=cy+y*R;g.fillStyle=T.a;g.beginPath();g.arc(X,Y-34*q,20*q,0,7);g.fill();g.beginPath();g.moveTo(X-15*q,Y-24*q);g.lineTo(X+15*q,Y-24*q);g.lineTo(X,Y);g.fill()}}
  font(g,190,700,T);g.textAlign='center';g.textBaseline='alphabetic';g.fillStyle=T.fg;g.fillText(Math.round(s.num*io(t/1.6)),540,500);words(g,s.text,540,1350,84,700,T.fg,T,t-.4,{align:'center',mw:900,max:2})},
 // {text,sub}: an award medal with rays and confetti
 medal(g,s,t,T){const cx=540,cy=820,q=back((t-.1)/.8);g.save();g.translate(cx,cy);for(let i=0;i<16;i++){g.save();g.rotate(i/16*6.283+t*.2);g.fillStyle=T.c;g.globalAlpha=.28*P(t,.2,.6);g.beginPath();g.moveTo(-34,0);g.lineTo(34,0);g.lineTo(90,-620);g.lineTo(-90,-620);g.fill();g.restore()}
  g.scale(q,q);g.fillStyle=T.b;g.beginPath();g.moveTo(-150,-420);g.lineTo(-40,-420);g.lineTo(60,-150);g.lineTo(-40,-150);g.fill();g.beginPath();g.moveTo(150,-420);g.lineTo(40,-420);g.lineTo(-60,-150);g.lineTo(40,-150);g.fill();g.fillStyle=T.a;g.beginPath();g.arc(0,30,215,0,7);g.fill();g.strokeStyle=T.bg;g.lineWidth=10;g.beginPath();g.arc(0,30,178,0,7);g.stroke();g.fillStyle=T.bg;g.beginPath();for(let k=0;k<10;k++){const r=k%2?52:118,a=k/10*6.283-1.57;g.lineTo(Math.cos(a)*r,30+Math.sin(a)*r)}g.fill();g.restore();
  for(let i=0;i<46;i++){const x=rnd(i)*W,v=250+rnd(i+9)*260,y=-60+(t-.4)*v-rnd(i+20)*300;if(t<.4||y>H)continue;g.save();g.translate(x+30*Math.sin(t*3+i),y);g.rotate(t*3+i);g.fillStyle=[T.a,T.b,T.fg][i%3];g.fillRect(-11,-7,22,14);g.restore()}
  const y=words(g,s.text,540,1180,100,700,T.fg,T,t-.4,{align:'center',mw:900,max:2});if(s.sub)words(g,s.sub,540,y+10,56,500,T.fg,T,t-.8,{align:'center',mw:900,max:2})},
 // {text,base,floors:[...]}: a building that stacks up on a foundation
 stack(g,s,t,T){words(g,s.text,90,360,104,700,T.fg,T,t,{max:3});const n=s.floors.length,bh=130;const blk=(i,label,w,col,ink,at)=>{const q=P(t,at,.5);if(q<=0)return;const y=1430-i*bh-(1-q)*700+(q>=1?0:0);g.globalAlpha=Math.min(1,q*2);rr(g,540-w/2,y,w,bh-12,14,col);g.fillStyle=ink;g.textAlign='center';g.textBaseline='middle';let px=60;for(;;px-=3){font(g,px,700,T);if(g.measureText(label).width<w-40)break}g.fillText(label,540,y+bh/2-3);g.globalAlpha=1};blk(0,s.base,900,T.a,ink(T.a,T),.3);s.floors.forEach((f,i)=>blk(i+1,f,740-i*60,i%2?T.c:T.b,ink(i%2?T.c:T.b,T),(s.at?.[i])??(1+i*.35)))},
 // {text,left:[title,[items]],right:[title,[items]]}: a balance scale that settles level
 scale(g,s,t,T){words(g,s.text,90,360,96,700,T.fg,T,t,{max:2});const L=P(t,s.at?.[0]??.6,.7),R=P(t,s.at?.[1]??1.8,.7),a=(R-L)*.2+.02*Math.sin(t*4)*Math.exp(-Math.max(0,t-(s.at?.[1]??1.8)-.5)*2)*(R>0?1:0),cx=540,cy=760;g.fillStyle=T.fg;g.fillRect(cx-9,cy,18,680);rr(g,cx-170,1430,340,30,15,T.fg);g.save();g.translate(cx,cy);g.rotate(a);rr(g,-340,-11,680,22,11,T.fg);g.restore();g.fillStyle=T.a;g.beginPath();g.arc(cx,cy,30,0,7);g.fill();
  [[-1,s.left,T.b,L],[1,s.right,T.a,R]].forEach(([d,b,col,q])=>{const X=cx+d*330*Math.cos(a),Y=cy+d*330*Math.sin(a);g.strokeStyle=T.fg;g.lineWidth=5;g.beginPath();g.moveTo(X-170,Y+430);g.lineTo(X,Y);g.lineTo(X+170,Y+430);g.stroke();g.beginPath();g.moveTo(X-195,Y+430);g.quadraticCurveTo(X,Y+540,X+195,Y+430);g.fillStyle=T.fg;g.fill();const h=(b[1].length*78+16)*q;b[1].forEach((it,k)=>{const y=Y+430-(k+1)*78-(1-q)*500;g.globalAlpha=Math.min(1,q*2);rr(g,X-150,y,300,70,10,col);g.fillStyle=ink(col,T);g.textAlign='center';g.textBaseline='middle';let px=38;for(;;px-=2){font(g,px,700,T);if(g.measureText(it).width<280)break}g.fillText(it,X,y+37)});g.globalAlpha=q;font(g,46,700,T);g.fillStyle=T.fg;g.textAlign='center';g.fillText(b[0],X,Y+590);g.globalAlpha=1})},
 // {bubbles:[[who 0/1,text],...],at:[...]}: chat bubbles, good for question and answer
 chat(g,s,t,T){let y=420;s.bubbles.forEach(([me,tx],i)=>{const q=back((t-(s.at?.[i]??i*1.4))/.45);font(g,56,500,T);const L=wrap(g,tx,640),w=Math.max(...L.map(l=>g.measureText(l).width))+80,h=L.length*76+60;if(q>0){const x=me?990-w:90;g.save();g.translate(me?990:90,y+h);g.scale(q,q);g.translate(-(me?990:90),-(y+h));rr(g,x,y,w,h,36,me?T.a:T.c);g.fillStyle=ink(me?T.a:T.c,T);g.textAlign='left';g.textBaseline='alphabetic';L.forEach((l,k)=>g.fillText(l,x+40,y+82+k*76));g.restore()}y+=h+36})},
 // {text,points:[[year,label],...],at:[...]}: a winding road with stops
 road(g,s,t,T){words(g,s.text,90,340,92,700,T.fg,T,t,{max:2});const n=s.points.length,pt=u=>[540+330*Math.sin(u*Math.PI*(n-1)+1.57)*(1),1470-u*800],p=io(t/((s.dur||3.5)));for(const [w,c,e] of [[76,T.c,1],[14,T.a,p]]){g.beginPath();for(let i=0;i<=120;i++){const u=i/120*e;g.lineTo(...pt(u))}g.strokeStyle=c;g.lineWidth=w;g.lineCap=g.lineJoin='round';g.stroke()}
  s.points.forEach(([yr,lb],i)=>{const u=i/(n-1),q=back((t-(s.at?.[i]??u*(s.dur||3.5)*.9))/.5);if(q<=0)return;const [x,y]=pt(u),r=x>540;g.fillStyle=T.a;g.beginPath();g.arc(x,y,38*q,0,7);g.fill();g.globalAlpha=cl(q);g.textAlign=r?'right':'left';g.textBaseline='alphabetic';g.fillStyle=T.fg;const X=r?x-64:x+64;font(g,64,700,T);g.fillText(yr,X,y-2);font(g,42,500,T);wrap(g,lb,480).forEach((l,k)=>g.fillText(l,X,y+50+k*50));g.globalAlpha=1})},
 // {image,text,sub}: a photo from photos/ with a slow zoom. Use only photos Rahul supplied
 photo(g,s,t,T){const m=IM[s.image];if(m){const k=Math.max(W/m.width,H/m.height)*(1.02+.02*t);g.drawImage(m,(W-m.width*k)/2,(H-m.height*k)/2,m.width*k,m.height*k)}const q=P(t,.2,.6);g.fillStyle=T.bg;g.fillRect(0,1080+(1-q)*840,W,840);const y=words(g,s.text,90,1130,96,700,T.fg,T,t-.5,{max:2});if(s.sub)words(g,s.sub,90,y+10,52,500,T.a,T,t-.9,{max:2})},
 // {text,sub}: bold statement with moving shapes
 big(g,s,t,T){for(let i=0;i<6;i++){const q=back((t-i*.08)/.9);g.fillStyle=[T.c,T.b,T.a][i%3];g.globalAlpha=i%3?.95:1;g.beginPath();const r=(90+rnd(i)*120)*q;g.arc([960,80,900,200,620,1000][i]+18*Math.sin(t+i),[1500,1620,330,1330,1720,1180][i]+18*Math.cos(t*.8+i),r,0,7);g.fill()}g.globalAlpha=1;const y=words(g,s.text,90,480,140,700,T.fg,T,t,{max:5,lh:1.14,gap:.12});if(s.sub)words(g,s.sub,90,y+30,58,500,T.fg,T,t-1,{max:3})},
 // {text,date,left,right:[a,b]}: an instant photo of a two-sided sheet, with a camera flash
 snap(g,s,t,T){words(g,s.text,90,360,118,700,T.fg,T,t,{max:2,lh:1.12});const q=back((t-.5)/.7);if(q>0){g.save();g.translate(540,1110);g.rotate(-.05*q+.008*Math.sin(t*1.3));g.scale(q,q);rr(g,-370,-400,740,850,22,'#ffffff');rr(g,-325,-355,650,640,10,T.c);
  const col=(x,y,w,h,c,l,at)=>{const p=P(t,at,.6);if(p<=0)return;rr(g,x,y+h*(1-p),w,h*p,10,c);g.globalAlpha=cl(p*2-1);g.fillStyle=ink(c,T);g.textAlign='center';g.textBaseline='middle';let px=50;for(;;px-=2){font(g,px,700,T);if(g.measureText(l).width<w-30||px<24)break}g.fillText(l,x+w/2,y+h/2);g.globalAlpha=1};
  col(-300,-330,290,590,T.a,s.left,1.1);col(10,-330,290,230,T.b,s.right[0],1.5);col(10,-88,290,348,T.fg,s.right[1],1.9);
  font(g,62,700,T);g.textAlign='center';g.textBaseline='middle';g.fillStyle=T.bg;g.fillText(s.date,0,370);g.restore()}
  const f=1-cl((t-.5)/.6);if(t>.5&&f>0){g.globalAlpha=f*.9;g.fillStyle='#ffffff';g.fillRect(0,0,W,H);g.globalAlpha=1}},
 // {text,cta}: closing card
 end(g,s,t,T){for(let i=0;i<5;i++){g.strokeStyle=i%2?T.c:T.b;g.lineWidth=26;g.globalAlpha=.9*P(t,i*.06,.6);g.beginPath();g.arc(1080,1920,300+i*150+20*Math.sin(t*1.5+i),0,7);g.stroke()}g.globalAlpha=1;words(g,s.text,90,470,118,700,T.fg,T,t,{max:4,lh:1.16});const q=back((t-.8)/.5)*(1+.03*Math.sin(t*5));if(q>0){g.save();g.translate(300,1180);g.scale(q,q);font(g,54,700,T);const w=Math.max(420,g.measureText(s.cta).width+90);rr(g,-210,-62,w,124,62,T.a);g.fillStyle=T.bg;g.textAlign='center';g.textBaseline='middle';g.fillText(s.cta,-210+w/2,4);g.restore()}}
};
const swap=(T,v)=>v=='a'?{...T,bg:T.a,fg:T.bg,a:T.bg,b:T.fg,c:T.b}:v=='b'?{...T,bg:T.b,fg:T.bg,a:T.a==T.b?T.fg:T.bg,b:T.a,c:T.fg}:T;
function frame(g,D,now){const T0=THEMES[D.theme];let i=0;while(i<D.scenes.length-1&&now>=D.T[i+1]-.35)i++;
 const one=k=>{const s=D.scenes[k],T=swap(T0,s.bg);g.save();g.globalAlpha=1;g.fillStyle=T.bg;g.fillRect(0,0,W,H);S[s.type](g,s,now-(k?D.T[k]-.2:-.6),T);if(s.type!='photo')brand(g,T,T.fg);g.restore()};
 const st=i?D.T[i]-.35:-9,k=io((now-st)/.5);if(i&&k<1){one(i-1);g.save();g.beginPath();if(T0.wipe=='circle')g.arc(540,960,1120*k,0,7);else if(T0.wipe=='left')g.rect(W*(1-k),0,W,H);else g.rect(0,H*(1-k),W,H);g.clip();one(i);g.restore()}else one(i)}
