const data=[
['RV2Lean',1,'Lift RISC-V binaries into Lean 4 and prove claims about the exact instruction bytes.','M5 5H19V19H5Z M9 9H15V15H9Z M9 2V5M15 2V5M9 19V22M15 19V22M2 9H5M2 15H5M19 9H22M19 15H22'],
['Stateright-TL',2,'Check safety and liveness in finite Rust models with LTL, CTL, CTL* and fairness assumptions.','M10 6 5 15M14 6 19 15M8 18H16 M15 5a3 3 0 1 1-6 0 3 3 0 1 1 6 0M8 18a3 3 0 1 1-6 0 3 3 0 1 1 6 0M22 18a3 3 0 1 1-6 0 3 3 0 1 1 6 0'],
['wasm2lean',1,'Translate WebAssembly functions into Lean definitions with kernel-checked certificates.','M12 2 21 7V17L12 22 3 17V7Z M3 7 12 12 21 7M12 12V22M8 5 16.5 9.5'],
['Verilog2Lean',1,'Represent Verilog hardware designs in Lean 4 to reason about circuit behavior.','M2 17H7V7H13V17H19V7H22'],
['Stateright Frontends',2,'Write verification harnesses in Go, C, C++, Java, Python, JavaScript or TypeScript.','M7 6 1 12 7 18M17 6 23 12 17 18M14 3 10 21'],
['Property Scout',2,'Find candidate properties in code and evaluate them with model checking.','M17 10a7 7 0 1 1-14 0 7 7 0 1 1 14 0M15 15 22 22M7 10 9 12 13 8'],
['Python-Lean',1,'Translate Python programs into Lean and study which properties carry over to the implementation.','M9 3Q5 3 5 7V9L2 12 5 15V17Q5 21 9 21M15 3Q19 3 19 7V9L22 12 19 15V17Q19 21 15 21'],
['Proof Rosetta',3,'Trace claims in research papers to Lean theorems and compare assumptions and conclusions.','M12 6Q7 3 2 5V19Q7 17 12 20Q17 17 22 19V5Q17 3 12 6V20'],
['Constrained Math English',3,'Express mathematical statements in a controlled language with a precise Lean interpretation.','M19 6V3H5L13 12 5 21H19V18'],
['ESP-NOW Protocols',4,'Explore Rust protocol implementations for ESP32-C3 devices alongside simulations and verification evidence.','M2 8Q12 0 22 8M5 12Q12 6 19 12M8 16Q12 12 16 16M11 20H13','espnow-protocols-rust']]
const labels=['All projects','Lean','Model checking','Formalization','Embedded'],select=s=>document.querySelector(s)
labels.forEach((l,i)=>{let b=document.createElement('button');b.textContent=l;b.onclick=()=>{document.querySelectorAll('.filters button').forEach(x=>x.setAttribute('aria-pressed',x===b));select('.grid').innerHTML=data.filter(d=>!i||d[1]===i).map(([n,k,p,d,r])=>'<a class=project href="https://github.com/ANRGUSC/'+(r||n.toLowerCase().replaceAll(' ','-'))+'"><div class=top><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><path d="'+d+'"/></svg><span class=tag>'+labels[k]+'</span></div><h3>'+n+'</h3><p>'+p+'</p><span class=repo>'+select('.gh svg').outerHTML+'View on GitHub</span></a>').join('')};select('.filters').append(b)})
select('.filters button').click()
const c=select('canvas'),g=c.getContext('2d'),btn=select('.pause'),{sin,cos,PI}=Math
let angle=.28,run=!matchMedia('(prefers-reduced-motion: reduce)').matches,drag=false,last=0
function draw(){
let w=c.clientWidth,h=c.clientHeight,s=Math.min(w/7.7,h/7.45)
g.setTransform(c.width/w,0,0,c.height/h,0,0);g.clearRect(0,0,w,h);g.translate(w*.51,h*.49)
let rings=[]
for(let i=0;i<260;i++){
let t=i*PI/130,a=2*t+angle,r=1.94+.83*cos(3*t),z=1.04*sin(3*t),u=-2.49*sin(3*t),v=3.12*cos(3*t),b=Math.atan2(u,2*r),f=Math.atan2(v,Math.hypot(u,2*r)),ring=[]
for(let j=0;j<40;j++){
let m=.69*cos(j*PI/20),n=.69*sin(j*PI/20),x=r*cos(a)+m*cos(a-b)-n*sin(f)*sin(b-a),y=r*sin(a)+m*sin(a-b)-n*sin(f)*cos(a-b),Z=z+n*cos(f)
ring.push([s*x,s*(y*.82-Z*.572),y*.572+Z*.82])
}rings.push(ring)}
let faces=[]
rings.forEach((ring,i)=>ring.forEach((p,j)=>{let q=rings[(i+1)%260],k=(j+1)%40;faces.push([p,q[j],q[k],ring[k],p[2]+q[k][2]])}))
faces.sort((a,b)=>a[4]-b[4]);g.lineWidth=.74
for(let [a,b,d,e,z] of faces){let area=Math.abs((b[0]-a[0])*(e[1]-a[1])-(b[1]-a[1])*(e[0]-a[0]));g.beginPath();g.moveTo(...a);g.lineTo(...b);g.lineTo(...d);g.lineTo(...e);g.closePath();g.fillStyle='hsl(351 76% '+Math.min(98,81+area*520/s/s+z*1.6)+'%)';g.fill();g.strokeStyle='hsl(352 88% '+(34+z*2)+'%)';g.stroke()}}
new ResizeObserver(()=>{c.width=c.clientWidth*2;c.height=c.clientHeight*2;draw()}).observe(c)
function label(){btn.textContent=run?'Ⅱ':'▶';btn.setAttribute('aria-label',(run?'Pause':'Resume')+' rotation')}
label();btn.onclick=()=>{run=!run;label()}
c.onpointerdown=e=>{drag=e.clientX;c.setPointerCapture(e.pointerId)};c.onpointermove=e=>{if(drag!==false){angle+=(e.clientX-drag)/140;drag=e.clientX;draw()}};c.onlostpointercapture=()=>drag=false
function tick(t){if(run&&drag===false&&t-last>60&&c.getBoundingClientRect().bottom>0){angle+=.00009*Math.min(100,t-last);last=t;draw()}requestAnimationFrame(tick)}requestAnimationFrame(tick)
