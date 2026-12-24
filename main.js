const data = [
  ["Verilog2Lean", 1, "Translate Verilog and SystemVerilog circuits into executable Lean models and prove properties of their outputs.", "M2 17H7V7H13V17H19V7H22"],
  ["Stateright-TL", 2, "Lean verifies the serial Rust LTL kernel and connects Rust CTL and fair CTL* loops to their semantics under adapter contracts.", "M10 6 5 15M14 6 19 15M8 18H16 M15 5a3 3 0 1 1-6 0 3 3 0 1 1 6 0M8 18a3 3 0 1 1-6 0 3 3 0 1 1 6 0M22 18a3 3 0 1 1-6 0 3 3 0 1 1 6 0"],
  ["Stateright Frontends", 2, "Explore finite models written in Go, C, C++, Java, Python, JavaScript, TypeScript or Rattle; replay counterexamples with either checker.", "M7 6 1 12 7 18M17 6 23 12 17 18M14 3 10 21"],
  ["Wasm2Lean", 1, "Lift WebAssembly bytes into Lean equations and check that they describe execution under the project’s Wasm semantics.", "M12 2 21 7V17L12 22 3 17V7Z M3 7 12 12 21 7M12 12V22M8 5 16.5 9.5"],
  ["RV2Lean", 1, "Prove properties of linked RV32IM and RV32IMC functions against their exact instruction bytes in Lean 4.", "M5 5H19V19H5Z M9 9H15V15H9Z M9 2V5M15 2V5M9 19V22M15 19V22M2 9H5M2 15H5M19 9H22M19 15H22"],
  ["ARM2Lean", 1, "New project for Lean 4 verification of compiled AArch64 (ARM64) functions, with early cross-architecture proofs linking ARM64 and RV32IM implementations.", "M5 5H19V19H5Z M9 15V9H15V15M9 12H15M9 2V5M15 2V5M9 19V22M15 19V22M2 9H5M2 15H5M19 9H22M19 15H22", "arm2lean"],
  ["AnTT2Lean", 1, "Translate checked AnTT exports into Lean 4 and distinguish translated declarations from theorems proved in Lean.", "M2 4H9V13H2Z M15 11H22V20H15Z M12 5H19V8M5 16V19H12"],
  ["Rattle2Rust", 4, "Rattle-to-Rust translation for embedded RISC-V, with Lean proofs and RV32 machine-code evidence for an ESP32-C3 energy-meter demonstration.", "M3 6H16L12 2M16 6L12 10M21 18H8L12 14M8 18L12 22", "rattle2rust"],
  ["rattlec", 2, "Run a subset of Rattle with runtime contract checks and explore finite models with Stateright.", "M3 4H21V20H3Z M7 9L10 12L7 15M13 15H17"],
  ["Property Scout", 2, "Check requirements and branching-time recovery in finite models, replay counterexamples and track evidence across revisions.", "M17 10a7 7 0 1 1-14 0 7 7 0 1 1 14 0M15 15 22 22M7 10 9 12 13 8"],
  ["Kafka through Envoy", 2, "Model Kafka client retries under routing failures and compare recovery strategies with live broker experiments.", "M3 3H9V9H3Z M15 15H21V21H15Z M6 9V18H12M9 6H18V12", "kafka-envoy-mc"],
  ["Python-Lean", 1, "Translate Python programs into Lean and study which properties carry over to the implementation.", "M9 3Q5 3 5 7V9L2 12 5 15V17Q5 21 9 21M15 3Q19 3 19 7V9L22 12 19 15V17Q19 21 15 21"],
  ["ESP-NOW Protocols", 4, "Explore Rust protocol implementations for ESP32-C3 devices alongside simulations and verification evidence.", "M2 8Q12 0 22 8M5 12Q12 6 19 12M8 16Q12 12 16 16M11 20H13", "espnow-protocols-rust"],
  ["Proof Rosetta", 3, "Trace claims in research papers to Lean theorems and compare assumptions and conclusions.", "M12 6Q7 3 2 5V19Q7 17 12 20Q17 17 22 19V5Q17 3 12 6V20"],
  ["Constrained Math English", 3, "Express mathematical statements in a controlled language with a precise Lean interpretation.", "M19 6V3H5L13 12 5 21H19V18"],
  ["cLEANsheet", 3, "Audit Lean repositories for proof and packaging issues and reproduce kernel checks in a clean environment.", "M5 3H19V21H5Z M8 8H16M8 13L11 16L16 11", "cLEANsheet"],
  ["Stellar Smart Contract Benchmark", 1, "Browse a preliminary catalog of Soroban contracts for verification experiments on WebAssembly.", "M4 3H20V21H4Z M8 8H16M8 12H16M8 16H13", "stellar-smartcontract-benchmark"],
  ["Identify Protocol Theorems", 3, "Trace protocol requirements to code and rank candidate theorems with explicit assumptions and proof strategies.", "M4 21V3M4 4H19L15 9L19 14H4"],
  ["Fast Lean Prove", 3, "Guide a coding agent through Lean proofs by reusing checked lemmas and separating independent proof obligations.", "M13 2L4 14H11L10 22L20 9H13Z"],
  ["Soroban Escrow",2,"Compare settlement and progress in two finite dual-deposit escrow designs using Stateright-TL and Lean.","M4 7H20V18H4Z M8 7V4H16V7 M8 12H16","sdde"],
  ["Lean Engineering Study",3,"Study Lean adoption in engineering research with clean-room checks and replication artifacts.","M4 3H20V21H4Z M8 15V18M12 11V18M16 7V18","lean-engineering-study"],
  ["Metropolis Escape",3,"Explore machine-checked Lean proofs for mathematical results on Metropolis escape.","M4 19V5H20 M6 17L11 12L15 14L20 7","metropolis-escape-proofs"],
  ["Markov Block Hierarchy",3,"Explore the paper’s claims and Lean proof dependencies through the Proof Rosetta reader.","M4 5H9V10H4Z M15 5H20V10H15Z M9 15H15V20H9Z M9 8H15M7 10L12 15M17 10L12 15","markov-block-hierarchy-proof-atlas"],
  ["Restless Matchings",3,"Read Lean proof evidence and the manuscript on dynamic-oracle regret and efficient approximation.","M4 5H9V9H4Z M15 5H20V9H15Z M4 15H9V19H4Z M15 15H20V19H15Z M9 7L15 17M9 17L15 7","restless-matchings"],
]
const labels = ['All projects', 'Lean', 'Model checking', 'Formalization', 'Embedded']
const select = s => document.querySelector(s)

function projectCard([name, category, description, icon, repo = name.toLowerCase().replaceAll(' ', '-')]) {
  const tag = repo ? 'a' : 'article'
  const link = repo ? ` href="https://github.com/ANRGUSC/${repo}"` : ''
  const action = repo ? select('.gh svg').outerHTML + 'View on GitHub' : 'Private repository'
  return `<${tag} class="project"${link}>
    <div class="top">
      <svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><path d="${icon}"/></svg>
      <span class="tag">${labels[category]}</span>
    </div>
    <h3>${name}</h3><p>${description}</p><span class="repo">${action}</span>
  </${tag}>`
}

labels.forEach((label, index) => {
  const button = document.createElement('button')
  button.textContent = label
  button.onclick = () => {
    document.querySelectorAll('.filters button').forEach(b => b.setAttribute('aria-pressed', b === button))
    select('.grid').innerHTML = data.filter(row => !index || row[1] === index).map(projectCard).join('')
  }
  select('.filters').append(button)
})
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
