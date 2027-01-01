// Offline UI test, with independent full ordered-pair evaluation of Y.
"use strict";
const assert=require("node:assert/strict");
const fs=require("node:fs"),path=require("node:path"),vm=require("node:vm");
const [body,script]=fs.readFileSync(path.join(__dirname,"index.html"),"utf8").split(/<\/?script>/);
const tags=[...body.matchAll(/<[a-z][^>]*>/gi)].map(([t])=>{
  const a=Object.fromEntries([...t.matchAll(/([\w-]+)="([^"]*)"/g)].map(m=>m.slice(1,3)));
  const dataset=Object.fromEntries(Object.keys(a).filter(k=>k.startsWith("data-")).map(k=>[k.slice(5),a[k]]));
  return {id:a.id,dataset,a,setAttribute:(k,v)=>{a[k]=v}};
});
function get(id){
  const hits=tags.filter(t=>t.id===id);assert.equal(hits.length,1,id);return hits[0];
}
const all=sel=>tags.filter(t=>t.dataset[sel.slice(6,-1)]!==undefined);
const click=(attr,n)=>all("[data-"+attr+"]").find(t=>t.dataset[attr]===String(n)).onclick();
vm.runInNewContext(script,{document:{getElementById:get,querySelectorAll:all}});
const diag=(a,b,c)=>[a,0,0,0,b,0,0,0,c];
const A=[diag(1,-1,0),diag(0,2,-2),diag(-1,-1,2)],R=A.slice().reverse();
function mul(a,b){
  const out=Array(9).fill(0);
  for(let i=0;i<3;i++)for(let j=0;j<3;j++)for(let k=0;k<3;k++)out[3*i+j]+=a[3*i+k]*b[3*k+j];
  return out;
}
function read(h){
  const Q=Array(9).fill(0),ans=[0,0,0];
  for(const x of h){
    const m=mul(x,x),trace=m[0]+m[4]+m[8];
    m.forEach((v,i)=>Q[i]+=3*v-(i%4?0:trace));
  }
  for(let j=0;j<h.length;j++)for(let i=0;i<j;i++){
    const u=mul(mul(h[i],Q),h[j]),v=mul(mul(h[j],Q),h[i]);
    [7,2,3].forEach((n,k)=>ans[k]-=2*(u[n]-v[n]));
  }
  return ans.map(x=>x/3);
}
assert.deepEqual(read(A),[0,0,0]);assert.deepEqual(read(R),[0,0,0]);
assert.equal(get("answer").textContent,"+8k");
assert.equal(get("other").textContent,"−8k");
assert.equal(get("key").hidden,true);
for(const axis of [0,1,2])for(const sign of [1,-1]){
  click("axis",axis);click("sign",sign);
  const X=[...get("grid").innerHTML.matchAll(/<span[^>]*>([^<]+)<\/span>/g)].map(m=>Number(m[1].replace("−","-")));
  const cells=[[5,7],[2,6],[1,3]][axis];
  assert.deepEqual(X,Array.from({length:9},(_,n)=>n%4===0?(n===4*axis?-2:1):(cells.includes(n)?sign:0)));
  const expect=[0,0,0];expect[axis]=8*sign;
  assert.deepEqual(read([...A,X]),expect);
  assert.deepEqual(read([...R,X]),expect.map(v=>v?-v:0));
  assert.deepEqual(mul(mul(X,X),X),X.map(v=>4*v));
  assert.equal(get("answer").textContent,(sign>0?"+8":"−8")+"ijk"[axis]);
  assert.equal(get("other").textContent,(sign<0?"+8":"−8")+"ijk"[axis]);
  const p=get("arrowA").a,q=get("arrowB").a;
  assert.equal(Number(p.x2)+Number(q.x2),300);
  assert.equal(Number(p.y2)+Number(q.y2),256);
  assert.equal(Math.sign(Number(p.y2)-128),axis===2?-sign:sign);
  get("reveal").onclick();
  assert.equal(get("key").hidden,false);assert.match(get("first").textContent,/正順/);assert.match(get("second").textContent,/逆順/);
  get("reveal").onclick();
  assert.equal(get("key").hidden,true);assert.doesNotMatch(get("first").textContent,/正順/);
}
console.log("PASS index.html: 6 conditions, 12 full history responses, arrows, reveal controls (simulated DOM).");
