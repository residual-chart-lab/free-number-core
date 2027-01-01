/* Offline JS checks with DOM doubles. No browser or npm packages required. */
const assert=require("node:assert/strict"),fs=require("node:fs"),vm=require("node:vm"),path=require("node:path");
const html=fs.readFileSync(path.join(__dirname,"direct.html"),"utf8");
function element(){
 return {value:"",style:{},children:[],appendChild(x){this.children.push(x)},setAttribute(k,v){this[k]=v}};
}
const nodes=new Map();
for(const [tag] of html.matchAll(/<[a-z][a-z0-9]*\b[^>]*>/gi)){
 const id=tag.match(/\bid="([^"]+)"/)?.[1];
 if(!id)continue;
 assert.ok(!nodes.has(id),"duplicate "+id);
 const el=element();el.value=tag.match(/\bvalue="([^"]*)"/)?.[1]??"";nodes.set(id,el);
}
const get=id=>{assert.ok(nodes.has(id),"missing "+id);return nodes.get(id)};
const page={document:{getElementById:get,createElement:element}};
const src=html.split("<script>")[1].split("</script>")[0];
vm.runInNewContext(src+'\nglobalThis.api={terms,search,grid,buttons,offWords,view:()=>view};',page);
const {terms,search,grid,buttons,offWords,view}=page.api;
const text=k=>get(k).textContent, click=k=>get(k).onclick();
function original(){
 assert.equal(text("length"),"1,000,000,000,005");
 assert.equal(text("count"),"81");assert.equal(text("depth"),"2");
 assert.equal(text("g1"),"123,456,789,013");assert.equal(text("g2"),"679,012,344,572");
 assert.equal(text("result"),"+4k");assert.equal(text("energy"),"E = 64");
 assert.deepEqual(Array.from(view().log[0].values),[0n,0n,4n]);
}
original();
for(let i=1;i<=81;i++){
 get("slider").value=String(i);get("slider").oninput();
 assert.ok(text("step").includes(i+" / 81"));
 assert.ok(!/NaN|undefined|Infinity/.test(text("decision")+text("zone")+text("explain")));
}
assert.ok(text("explain").includes(text("g1")));assert.ok(get("next").disabled);
click("prev");assert.equal(get("slider").value,"80");
click("next");click("switch");assert.ok(text("step").includes("左を探す"));
buttons[4].onclick();assert.equal(text("result"),"0");assert.equal(text("energy"),"E = 0");
buttons[15].onclick();assert.equal(text("result"),"0");assert.equal(text("energy"),"E = 64");
click("off");assert.equal(text("result"),"0");assert.equal(text("energy"),"E = 0");
buttons[4].onclick();assert.equal(text("result"),"+4i");assert.equal(text("energy"),"E = 48");
buttons[1].onclick();assert.equal(text("result"),"−4i");assert.equal(text("energy"),"E = 48");
click("on");original();
click("tiny");assert.equal(text("length"),"5");assert.equal(text("g1"),"1");assert.equal(text("g2"),"4");assert.equal(text("result"),"+4k");
for(const v of ["","1,5","-3","5.5","1e10","9999999999999999"]){
 get("a").value=v;get("a").oninput();assert.ok(get("summary").hidden&&get("content").hidden&&!get("warn").hidden);
}
get("a").value="１２３，４５６";get("a").oninput();assert.ok(!get("content").hidden);assert.equal(text("length"),"123,461");
for(const id of ["a","b","c"]) get(id).value="999999999999999";
get("a").oninput();
assert.equal(text("length"),"3,000,000,000,000,001");assert.equal(text("g1"),"1,000,000,000,000,000");
assert.equal(text("g2"),"2,000,000,000,000,001");
assert.equal(view().log[0].values[2],4n);
click("big");original();

// Independent Hamilton multiplication on actual small strings, including
// all 16 choices of omission or basis probes at two candidate gaps.
function rawResponse(rows,gaps,x,y){
 const prod=(label,[a,b,c,d])=>[[a,b,c,d],[-b,a,-d,c],[-c,d,a,-b],[-d,-c,b,a]][label];
 const sum=[0,0,0,0];
 for(const [w,c] of rows){
    let r=[c,0,0,0];
    for(let k=0;k<w.length;k++){
      r=prod(" ijk".indexOf(w[k]),r);
      if(k+1===gaps[0])r=prod(x,r);
      if(k+1===gaps[1])r=prod(y,r);
    }
    r.forEach((a,i)=>sum[i]+=a);
 }
 return sum.map(BigInt);
}
let trials=0;
function check(rows,gaps,actual){
 for(const {l,r,result} of actual.rows){
   assert.deepEqual(Array.from(result),rawResponse(rows,gaps,l,r));++trials;
 }
}
check([["iiikj",1],["iijik",1],["iikji",1],["ikjii",-1],["jikii",-1],["kjiii",-1]],[2,3],grid(offWords,[2n,3n]));
for(let a=0;a<=4;a++)for(let b=0;b<=4;b++)for(let c=0;c<=4;c++){
 const w=terms(BigInt(a),BigInt(b),BigInt(c)),o=search(w),gaps=[a+1,a+b+3];
 assert.deepEqual(Array.from(o.gaps),gaps.map(BigInt));
 assert.deepEqual(Array.from(o.log[0].values),[0n,0n,4n]);
 const rows=[];
 for(const i of ["ii","jj"])for(const j of ["ii","jj"])
   rows.push(["i".repeat(a)+i+"k".repeat(b)+j+"j".repeat(c),i===j?1:-1]);
 const mat=grid(w,o.gaps);
 check(rows,gaps,mat);assert.deepEqual(Array.from(mat.sums),[0n,0n,0n,64n]);
 for(const q of o.log){
   const open=gaps.filter(g=>BigInt(g)<=q.m||q.keep.includes(BigInt(g)));
   assert.equal(q.values[2],open.length===2?4n:0n);
 }
}
console.log("PASS simulated DOM: 81 search steps, 15-digit input, axis choices and cancellation.");
console.log("PASS raw products:",trials,"responses, 125 compressed examples plus middle-off control.");
