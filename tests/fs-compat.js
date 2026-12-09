// Test helper for the course layer (docs/courses-design.md 2.1): gives a mocked Firestore (collection(c).doc(id) with get
// and set) what the app now uses: sub-collections (doc(id).collection(sub).doc(id2), kept in the same mock under the id
// "id/sub/id2", so users/u1/courses/y9 is cloud["u1/courses/y9"]) and batch() (set(ref, data, options) queued; commit()
// applies them in order). Used by the Node suites (require) and put into the page by the browser parent suites (source).
function fsCompat(make){return()=>{const fs=make();
  const sub=(col,path)=>Object.assign({},col.doc(path),{collection:s=>({doc:id2=>sub(col,path+'/'+s+'/'+id2)})});
  return Object.assign({},fs,{collection:c=>{const col=fs.collection(c);return Object.assign({},col,{doc:id=>sub(col,id)});},
    batch:()=>{const ops=[];return{set(ref,d,o){ops.push([ref,d,o]);return this;},async commit(){for(const[r,d,o]of ops)await r.set(d,o);}};}});};}
if(typeof module!=='undefined')module.exports=fsCompat;
