// Symbol toolbar inserts at the cursor, flexible forms (x^2, sqrt, pi, ±, ≥ …), and every stored answer self-matches.
// Usage: node toolbar.test.js [path/to/index.html]   (default: ../index.html)
const fs=require("fs");const h=fs.readFileSync(process.argv[2] || require("path").join(__dirname, "..", "index.html"),"utf8");
const code=[...h.matchAll(/<script>([\s\S]*?)<\/script>/g)][0][1].replace(/loadProgress\(\);renderHome\(\);\s*$/,"");
const doc={inp:null,getElementById(id){return id==="qi_0"?this.inp:null}};
const f=new Function("document","localStorage","firebase",code+";return{isCorrect,normalise,insertSym,CHAPTERS,buildQuestions,setQ:q=>{currentQuestions=q}};");
const A=f(doc,{getItem:()=>null,setItem(){}},undefined);
let fails=0,total=0;const ok=(c,m)=>{total++;if(!c)fails++;console.log((c?"PASS ":"FAIL ")+m)};
const m=(u,a)=>ok(A.isCorrect(u,{a}),`"${u}" matches "${a}"  [${A.normalise(u)} | ${A.normalise(a)}]`);
m("x^2+3x-10","x²+3x−10");m("x^12","x¹²");m("3(x-2)^2","3(x−2)²");m("2sqrt(3)","2√3");m("+-6 or +-10","±6 or ±10");m("25 cm²","25");
m("x^(2)","x²");m("sqrt5","√5");m("2pi","2π");m("x>=3","x≥3");m("x<=-1","x≤−1");m("2×3","2*3");m("25 cm^2","25");m("8 m³","8");
ok(!A.isCorrect("x^3",{a:"x²"}),"x^3 does NOT match x² (no false positive)");
ok(!A.isCorrect("√6",{a:"√5"}),"√6 does NOT match √5");
// toolbar insert in middle
const mk=(v,s,e)=>({value:v,selectionStart:s,selectionEnd:e??s,disabled:false,focused:false,focus(){this.focused=true},setSelectionRange(a,b){this.selectionStart=a;this.selectionEnd=b}});
doc.inp=mk("x+3",1);A.insertSym(0,0);ok(doc.inp.value==="x²+3"&&doc.inp.selectionStart===2&&doc.inp.focused,"toolbar ² inserted mid-text: "+doc.inp.value+" cursor "+doc.inp.selectionStart);
doc.inp=mk("2x",1);A.insertSym(0,10);ok(doc.inp.value==="2()x"&&doc.inp.selectionStart===2,"( ) inserts () with cursor between: "+doc.inp.value+" cursor "+doc.inp.selectionStart);
doc.inp=mk("3abc",1,4);A.insertSym(0,3);ok(doc.inp.value==="3√","replaces a selection: "+doc.inp.value);
// regression over all question pools
let n=0,bad=[];A.CHAPTERS.forEach(ch=>ch.questionPool.forEach(q=>{[q.a,...(q.alts||[])].forEach(x=>{n++;if(!A.isCorrect(x,q))bad.push(ch.id+": "+x);if(A.normalise(x)==="")bad.push(ch.id+": EMPTY "+x)})}));
ok(bad.length===0,`all ${n} pool answers/alts still self-match and none normalise to empty`+(bad.length?" "+bad.slice(0,5):""));
console.log(fails?fails+" FAILED":"ALL PASSED");console.log("RESULT "+(total-fails)+"/"+total);process.exit(fails?1:0);
