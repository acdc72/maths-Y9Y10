// Wrong answers that used to be accepted must be wrong; required right answers stay right.
// Usage: node false-positive.test.js [path/to/index.html]   (default: ../index.html)
const fs=require("fs");const h=fs.readFileSync(process.argv[2] || require("path").join(__dirname, "..", "index.html"),"utf8");const verbose=process.argv[3]==="v";
const code=[...h.matchAll(/<script>([\s\S]*?)<\/script>/g)][0][1].replace(/loadProgress\(\);renderHome\(\);\s*$/,"");
const A=new Function("document","localStorage","firebase","console",code+";return{isCorrect,normalise,CHAPTERS};")({getElementById:()=>null},{getItem:()=>null,setItem(){}},undefined,{warn(){},error(){},log(){}});
let fails=0,total=0;const ok=(c,m)=>{total++;if(!c)fails++;if(verbose||!c)console.log((c?"PASS ":"FAIL ")+m)};
const W=(u,a)=>ok(!A.isCorrect(u,{a}),`WRONG   "${u}" vs "${a}"`),R=(u,a)=>ok(A.isCorrect(u,{a}),`CORRECT "${u}" vs "${a}"`);
W("x^2+5x-10","x²+3x−10");W("x^2+3x","x²+3x−10");W("2m^2+3","2m²+3m");W("x^3","x²");W("√6","√5");W("2.5","25");W("25","2.5");
R("x^2+3x-10","x²+3x−10");R("2m^2+3m","2m²+3m");R("25 cm²","25");ok(A.isCorrect("24.9",{a:"25",q:"correct to 1 d.p."}),"24.9 vs 25 when 1 d.p. asked");ok(!A.isCorrect("24.9",{a:"25",q:"nearest whole number"}),"24.9 wrong for 25 when the nearest whole number is asked");R("5","x = 5");R("x=5","x = 5");R("3.5m","3.5");R("2sqrt(3)","2√3");R("+-6 or +-10","±6 or ±10");R("$1,200","1200");
let n=0,bad=[];A.CHAPTERS.forEach(ch=>ch.questionPool.forEach(q=>[q.a,...(q.alts||[])].forEach(x=>{n++;if(!A.isCorrect(x,q))bad.push(`ch${ch.id}: "${x}"`)})));
ok(!bad.length,`all ${n} stored answers/alts match themselves`+(bad.length?" — failing: "+bad.join(" | "):""));
const col=[],same=[];A.CHAPTERS.forEach(ch=>{const P=ch.questionPool;P.forEach((q,i)=>P.forEach((o,j)=>{if(i===j)return;if(A.isCorrect(o.a,q)){(A.normalise(o.a)===A.normalise(q.a)?same:col).push(`ch${ch.id}: answer "${o.a}" accepted for Q with answer "${q.a}"`)}}))});
console.log(`(info, text-identical only — see qa.test.js for the real cross-check) cross-check: ${col.length} loose collisions, ${same.length} pairs where two questions share the same answer`);col.slice(0,40).forEach(c=>console.log("  COLLISION "+c));
if(process.argv[3]==="v")same.forEach(c=>console.log("  same-answer "+c));
console.log(fails?fails+" FAILED":"ALL REQUIRED TESTS PASSED");console.log("RESULT "+(total-fails)+"/"+total);process.exit(fails?1:0);
