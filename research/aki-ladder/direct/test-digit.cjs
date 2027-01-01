/* Offline only. Run with node test-digit.cjs. No packages or browser required. */
"use strict";
const assert=require("node:assert/strict");
const fs=require("node:fs"),vm=require("node:vm"),path=require("node:path");
const html=fs.readFileSync(path.join(__dirname,"digit.html"),"utf8");
function node(){
 let text="";
 return {
   children:[],value:"",hidden:false,
   appendChild(n){this.children.push(n)},
   setAttribute(k,v){this[k]=v},
   set textContent(x){text=String(x);this.children=[]},
   get textContent(){return text+this.children.map(n=>n.textContent).join("")}
 };
}
const nodes=new Map();
for(const [tag] of html.matchAll(/<[a-z][a-z0-9]*\b[^>]*>/gi)){
 const id=tag.match(/\bid="([^"]+)"/)?.[1];
 if(!id)continue;
 assert.ok(!nodes.has(id),"duplicate "+id);
 const x=node();
 x.hidden=/\bhidden\b/.test(tag);
 x.value=tag.match(/\bvalue="([^"]*)"/)?.[1]??"";
 nodes.set(id,x);
}
const get=id=>{assert.ok(nodes.has(id),"missing "+id);return nodes.get(id)};
const env={document:{getElementById:get,createElement:node}};
const src=html.split("<script>")[1].split("</script>")[0];
vm.runInNewContext(src+"\nglobalThis.api={point,full,preset,cells,readInteger};",env);
const {point,full,preset,cells,readInteger}=env.api;
const click=id=>get(id).onclick(),read=id=>get(id).textContent;
const visible=()=>cells.filter(x=>!x.hidden);
const bits=()=>visible().map(x=>x.textContent).join("");
function initial(){
 assert.ok(!get("summary").hidden&&!get("detail").hidden&&get("warn").hidden);
 assert.equal(read("gap"),"1,499,999,999,999");
 assert.equal(read("probe"),"i");
 assert.equal(read("response"),"−2j");
 assert.equal(read("digit"),"1 ・ 右");
 assert.equal(read("globalValue"),"−21,000,000,000,000k");
 assert.equal(get("globalValue").children[0].textContent,"1,000,000,000,000");
 assert.match(read("globalNote"),/周期 3 桁を 333,333,333,333 回、余り 1 桁/);
 assert.equal(bits(),"010010010");
 assert.equal(cells[4]["aria-pressed"],"true");
 assert.ok(read("pointEq").endsWith("mod 7 = 4"));
}
initial();
click("next");assert.equal(read("response"),"+2i");click("prev");initial();
click("first");assert.ok(get("prev").disabled&&get("first").disabled);
assert.equal(read("gap"),"1");
click("last");assert.ok(get("next").disabled&&get("last").disabled);
assert.equal(read("gap"),"2,999,999,999,998");
click("small");assert.equal(bits(),"0100100");assert.match(read("ordinal"),/128 通りのうち第 19 位/);
cells[0].onclick();assert.equal(get("p").value,"1");assert.equal(read("probe"),"j");
cells[6].onclick();assert.equal(get("p").value,"7");
click("neg");assert.equal(bits(),"10");assert.equal(read("globalValue"),"−4k");
click("pos");assert.equal(bits(),"01");assert.equal(read("globalValue"),"+4k");
for(const xs of [[0,1,0,1],[1,0,0,1],[1,2,0,1],[2,1,1,1],[2,1,1,0],[2,1,-1,2],
                  [1,"",0,1],[1,1,1,"1,5"],[1,1,"1.9",3],["1e6",1,0,1],["9".repeat(25),1,0,1]]){
 preset(xs);
 assert.ok(get("summary").hidden&&get("detail").hidden&&!get("warn").hidden);
}
preset([1,1,0,1]);assert.equal(bits(),"0");assert.equal(read("globalValue"),"+2i");
get("m").value="９９９，９９９";get("m").oninput();
assert.equal(read("globalValue"),"−2999,999i");
assert.equal(readInteger("９９９，９９９"),999999n);
const max=10n**24n-1n;
preset([max,max,max-1n,max]);
assert.equal(read("gap"),"2,999,999,999,999,999,999,999,996");
assert.equal(read("probe"),"i");
assert.equal(get("last").disabled,true);
preset([10n**12n,10n**12n,1,59049]);
assert.match(read("globalNote"),/未計算/);
assert.equal(read("gap"),"2,999,999,999,998");
assert.equal(read("response"),"+2i");
click("big");initial();
console.log("PASS DOM controls, input bounds, long-period cutoff and trillion-bit default.");

// Direct signed real-coordinate products. The word is scanned from the left.
function left(x,[s,i,j,k]){
 if(x==="i")return [-i,s,-k,j];
 if(x==="j")return [-j,k,s,-i];
 if(x==="k")return [-k,-j,i,s];
 throw Error("unknown basis");
}
function raw(m,support){
 const sum=[0,0,0,0];
 for(let mask=0;mask<2**m;mask++){
   let q=[1,0,0,0];
   for(let p=0;p<m;p++){
     const minus=(mask>>p)&1,w=minus?"kii":"jjk";
     if(minus)q=q.map(z=>-z);
     for(let a=0;a<3;a++){
       q=left(w[a],q);
       if(a<2&&support[p]===3*p+a+1)q=left(a?"i":"j",q);
     }
   }
   q.forEach((z,i)=>sum[i]+=z);
 }
 return sum;
}
function asVector(unit,m){
 const a=[0,0,0,0];a[Math.abs(unit)-1]=Math.sign(unit)*2**m;return a;
}
assert.deepEqual(raw(1,[]),[0,0,0,0]);
assert.deepEqual(raw(1,[1]),[0,2,0,0]);
assert.deepEqual(raw(1,[2]),[0,0,-2,0]);
let supports=0;
for(let m=1;m<=7;m++){
 let list=[[]];
 for(let p=0;p<m;p++)list=list.flatMap(a=>[1,2].map(bit=>a.concat(3*p+bit)));
 list.sort((a,b)=>{
   for(let j=m-1;j>=0;j--)if(a[j]!==b[j])return a[j]-b[j];
   return 0;
 });
 for(const [k,s] of list.entries()){
   for(let p=1;p<=m;p++){
     const x=point(BigInt(m),BigInt(p),BigInt(k),BigInt(list.length));
     assert.equal(x.gap,BigInt(s[p-1]));
     assert.equal(x.probe,s[p-1]%3===1?"j":"i");
   }
   const f=full(BigInt(m),BigInt(k),BigInt(list.length));
   assert.deepEqual(asVector(f.unit,m),raw(m,s));
   supports++;
 }
}
console.log("PASS colex ordering and raw expansion of both tensor and insertions:",supports,"supports.");

// Small ordinals can be written down. Read from LSB, left-multiplying ±i/j.
// This avoids the page's product table, cycle skipping and modular exponent.
let digits=0,products=0;
for(let m=1n;m<=48n;m++)for(let v=1n;v<=24n;v++)for(let u=0n;u<v;u++){
 let ordinal=(u<<m)/v,q=[1,0,0,0];
 for(let p=1n;p<=m;p++){
   const b=ordinal&1n,x=point(m,p,u,v);
   assert.equal(x.bit,b);
   assert.equal(x.gap,3n*p-2n+b);
   q=b?left("j",q).map(x=>-x):left("i",q);
   ordinal>>=1n;
   digits++;
 }
 const i=q.findIndex(z=>z!==0);
 assert.equal(full(m,u,v).unit,(i+1)*q[i]);
 products++;
}
console.log("PASS direct binary fractions, including preperiods:",digits,"digits,",products,"products.");

// 1/7 = 0.001001..., so each triple contributes i*i*(-j) = j.
// 10^12 = 3*333333333333+1, j^333333333333 * i = -k.
const m=10n**12n,d=point(m,m/2n,1n,7n),f=full(m,1n,7n);
assert.equal(d.r,4n);assert.equal(d.gap,1499999999999n);assert.equal(d.bit,1n);
assert.equal(f.unit,-4);assert.equal(f.period,3);assert.equal(f.count,333333333333n);
assert.equal(full(m,1n,7n,2).unit,null);
assert.equal(full(m,1n,7n,3).unit,-4);
assert.equal(full(m,0n,1n).unit,1);
assert.equal(full(m,1n,2n).unit,-4); // (-j) i^(m-1) = ji = -k
console.log("PASS trillion-bit closed examples, sign and axis.");
