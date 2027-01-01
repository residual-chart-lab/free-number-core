// Run with node test-index.cjs. Inline page script, no external packages.
"use strict";
const assert=require("node:assert/strict");
const fs=require("node:fs"),vm=require("node:vm"),path=require("node:path");
const [body,script]=fs.readFileSync(path.join(__dirname,"index.html"),"utf8").split(/<\/?script>/);
const elements=[...body.matchAll(/<[a-z][^>]*>/gi)].map(([tag])=>{
  const attrs=Object.fromEntries([...tag.matchAll(/([\w-]+)="([^"]*)"/g)].map(m=>m.slice(1,3)));
  const dataset=Object.fromEntries(Object.keys(attrs).filter(s=>s.startsWith("data-")).map(k=>[k.slice(5),attrs[k]]));
  return {id:attrs.id,dataset,attrs,setAttribute:(k,v)=>{attrs[k]=v}};
});
function get(id){
  const hits=elements.filter(el=>el.id===id);
  assert.equal(hits.length,1,id);
  return hits[0];
}
const all=sel=>elements.filter(el=>el.dataset[sel.slice(6,-1)]!==undefined);
const ctx=vm.createContext({document:{getElementById:get,querySelectorAll:all}});
vm.runInContext(script,ctx);
const digits=all("[data-i]"),queries=all("[data-q]"),signals=all("[data-m]");
assert.deepEqual([digits.length,queries.length,signals.length],[10,4,4]);
const read=id=>[...get(id).innerHTML.matchAll(/<span[^>]*>([^<]+)<\/span>/g)].map(m=>Number(m[1].replace("−","-")));
const mask={B:[1,2,3],T:[4,5,6],J:[7,6,8],K:[6,9,10]};
const names=Object.keys(mask);
const query=q=>queries.find(b=>b.dataset.q===q).onclick();
assert.deepEqual(read("first"),read("second"));
for(const [q,vals] of Object.entries({T:[64,64,-64],J:[64,-64,64],K:[-64,64,64]})){
  query(q);
  assert.deepEqual(read("second"),vals);
}
get("adopt").onclick();
assert.deepEqual(read("first"),read("second"));
get("reset").onclick();
digits[5].onclick();  // Both histories start positive.
for(const q of names){
  query(q);
  const counts=new Map();
  let prev=0;
  for(let n=0;n<1024;n++){
    const g=n^(n>>1);  // Gray traversal toggles just one button.
    if(n)digits[Math.log2(prev^g)].onclick();
    prev=g;
    const row=read("second");
    assert.deepEqual(row,mask[q].map(i=>g&(1<<(i-1))?-64:64));
    assert.equal(get("verdict").textContent,row.includes(-64)?"返事が分かれる":"同じ返事になる");
    counts.set(row.join(),(counts.get(row.join())||0)+1);
  }
  assert.equal(counts.size,8);
  for(const n of counts.values())assert.equal(n,128);
  digits[Math.log2(prev)].onclick();
}
const cost=g=>Math.max(...g.map(s=>new Set([...s].flatMap(q=>mask[q])).size));
const best=[Infinity,Infinity,Infinity,Infinity];
let tried=0;
function assign(i,groups){
  if(i===4){
    tried++;
    const k=groups.length-1;
    best[k]=Math.min(best[k],cost(groups));
    return;
  }
  for(let j=0;j<=groups.length;j++){
    const h=groups.slice();h[j]=(h[j]||"")+names[i];assign(i+1,h);
  }
}
assign(0,[]);
assert.equal(tried,15);
assert.deepEqual(best,[10,6,5,3]);
for(const [i,b] of signals.entries()){
  b.onclick();
  const groups=[...get("groups").textContent.matchAll(/〔([^〕]+)〕/g)].map(m=>m[1].replaceAll("·",""));
  assert.equal(groups.length,i+1);
  assert.deepEqual([...groups.join("")].sort(),names.slice().sort());
  assert.equal(cost(groups),best[i]);
  assert.ok(get("costNote").textContent.includes("最大 "+best[i]+" ビット"));
}
console.log("PASS index.html: 4 x 1024 responses, 8 groups of 128 per query, 15 partitions, costs 10/6/5/3 (simulated DOM).");
