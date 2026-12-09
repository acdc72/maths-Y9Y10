// Sign-in and Firestore sync against a mocked Firebase (merge, signed-in saves, sign-out fallback).
// Usage: node signin-sync.test.js [path/to/index.html]   (default: ../index.html)
const fs=require("fs");const h=fs.readFileSync(process.argv[2] || require("path").join(__dirname, "..", "index.html"),"utf8");
const code=[...h.matchAll(/<script>([\s\S]*?)<\/script>/g)][0][1];
const els={};const el=id=>els[id]||(els[id]={id,style:{},textContent:"",innerHTML:"",classList:{toggle(){},add(){},remove(){}},append(...k){this.kids=k},set className(v){},appendChild(){},querySelectorAll:()=>[]});
globalThis.window={scrollTo(){}};const document={getElementById:el,querySelector:()=>({style:{},classList:{toggle(){},add(){},remove(){}}}),querySelectorAll:()=>[],createElement:t=>({tag:t,style:{},append(...k){this.kids=k},classList:{add(){}},appendChild(){},set innerHTML(v){},set className(v){}})};
const store={};const localStorage={getItem:k=>store[k]??null,setItem:(k,v)=>{store[k]=v}};
const cloud={};let authCb;
const firebase={initializeApp(){},auth:Object.assign(()=>({onAuthStateChanged:cb=>{authCb=cb},signOut(){}}),{GoogleAuthProvider:function(){}}),
 firestore:()=>({collection:c=>({doc:id=>({get:async()=>({exists:!!cloud[id],data:()=>cloud[id]}),set:async(d,o)=>{cloud[id]=o&&o.merge?{...(cloud[id]||{}),...d}:JSON.parse(JSON.stringify(d))}})})})};
firebase.firestore = require(require("path").join(__dirname, "fs-compat.js"))(firebase.firestore);  // course layer: sub-collections and batch()
const run=new Function("document","localStorage","firebase","alert",code+";return{get progress(){return progress},get cs(){return chapterScores},markChapterDone,setCh:c=>{currentChapter=c},setScores:s=>{scores=s}};");
const app=run(document,localStorage,firebase,()=>{});
let P=0,F=0;const ok=(c,m)=>{c?P++:F++;console.log((c?"PASS ":"FAIL ")+m)};
// signed out
app.setCh({id:3});app.setScores({0:true,1:true,2:false});app.markChapterDone();
ok(JSON.parse(store.y9progress)[3]===true,"signed out: markChapterDone saves progress to localStorage");
ok(JSON.parse(store.y9scores)[3].best===2&&JSON.parse(store.y9scores)[3].v===2,"signed out: version-2 score 2 saved to localStorage");
// sign in, cloud already has ch1 score 12, ch3 score 5
cloud.u1={progress:{"1":true},scores:{"1":12,"3":5}};
(async()=>{await authCb({uid:"u1",displayName:"Test User"});
ok(app.progress["1"]&&app.progress["3"],"sign-in: local + cloud progress merged");
ok(app.cs["3"].best===2&&app.cs["3"].legacy===5&&app.cs["1"]===12,"sign-in: v2 score wins over an old score, old score kept as legacy");
ok(cloud.u1.progress["3"]===true,"sign-in: merged progress written to Firestore users/{uid}");
app.setCh({id:4});app.setScores({0:true,1:true,2:true,3:true});app.markChapterDone();await new Promise(r=>setTimeout(r,10));
ok(cloud.u1.progress["4"]===true&&cloud.u1.scores["4"].best===4,"signed in: markChapterDone saves to Firestore");
ok(!JSON.parse(store.y9progress)["4"],"signed in: localStorage not written");
ok(els.navAuth.kids&&els.navAuth.kids[1].textContent==="Test User"&&els.navAuth.kids[0].textContent==="T","nav widget shows name + initial");
await authCb(null);
ok(!app.progress["4"]&&app.progress["3"],"sign-out: falls back to localStorage progress");
ok(els.navAuth.kids&&els.navAuth.kids[0].title==="Sign in with Google","sign-out: shows Google button");
console.log("RESULT "+P+"/"+(P+F));process.exit(F?1:0);
})();
