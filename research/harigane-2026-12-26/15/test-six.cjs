// Run with node test-six.cjs. Tests the embedded script without a browser or packages.
"use strict";
const assert=require("node:assert/strict");
const fs=require("node:fs"),path=require("node:path"),vm=require("node:vm");
const html=fs.readFileSync(path.join(__dirname,"six.html"),"utf8");
const [body,script]=html.split(/<\/?script>/);
const elements=[...body.matchAll(/<[a-z][^>]*>/gi)].map(([tag])=>{
  const attrs=Object.fromEntries([...tag.matchAll(/([\w-]+)="([^"]*)"/g)].map(m=>m.slice(1,3)));
  const dataset=Object.fromEntries(Object.keys(attrs).filter(s=>s.startsWith("data-")).map(k=>[k.slice(5),attrs[k]]));
  return {id:attrs.id,dataset,style:{},value:attrs.value||"",attrs,
          setAttribute:(k,v)=>{attrs[k]=v}};
});
function get(id){
  const hits=elements.filter(el=>el.id===id);
  assert.equal(hits.length,1,id);
  return hits[0];
}
const all=sel=>elements.filter(el=>el.dataset[sel.slice(6,-1)]!==undefined);
const ctx=vm.createContext({document:{getElementById:get,querySelectorAll:all}});
vm.runInContext(script,ctx);
function read(code){return JSON.parse(vm.runInContext("JSON.stringify("+code+")",ctx))}
const rows=read("rows");
const y=[[0,0,0,0,0,0],[0,0,0,-8,0,0],[0,0,0,0,8,0]];
const diff=[[0,0,0],[-8,8,0],[0,8,-8]];
const fmt=n=>n<0?"−8k":n>0?"+8k":"0";
const spans=id=>[...get(id).innerHTML.matchAll(/<span>([^<]+)<\/span>/g)].map(m=>m[1]);
assert.deepEqual(spans("ac"),y[1].map(fmt));
assert.deepEqual(spans("ca"),y[1].map(n=>fmt(-n)));
assert.deepEqual(rows.map(r=>r.y),y);
assert.deepEqual(rows.map(r=>r.d),diff);
assert.deepEqual(rows.map(r=>r.ab),[null,[-8,8],[-8,8]]);
assert.deepEqual(read("rows.map(({c})=>[response(A,Q3(c)),response(c,Q3(A))])"),[[-8,8],[-8,8],[-8,8]]);
assert.deepEqual(read("rows.map(({c})=>values(c))"),Array(3).fill([0,0,0]));
assert.deepEqual(read("values(C.concat(C))"),y[0]);
assert.equal(read("response(C,Q3(C))"),0);
assert.equal(get("result").textContent,"−8k");
const orders=all("[data-turn]"),buttons=all("[data-step]"),step=get("step");
assert.equal(orders.length,3);
assert.equal(buttons.length,6);
for(let r=0;r<3;r++){
  const previous=step.value;
  orders[r].onclick();
  assert.equal(step.value,previous);
  for(let i=0;i<6;i++){
    step.value=String(i+1);
    step.oninput();
    assert.equal(get("at").textContent,(i+1)+"拍目");
    assert.equal(get("result").textContent,fmt(y[r][i]));
    assert.equal(get("end").textContent,"0");
    assert.equal(get("prev").disabled,i===0);
    assert.equal(get("next").disabled,i===5);
    assert.equal(orders[r].attrs["aria-pressed"],"true");
    assert.equal(buttons[i].attrs["aria-pressed"],"true");
    assert.ok(buttons[i].innerHTML.endsWith(rows[r].marks[i]));
    assert.equal(get("status").textContent.startsWith("分離できる"),r!==0);
    for(let j=0;j<3;j++)assert.equal(get("d"+(j+1)).textContent,fmt(diff[r][j]));
    assert.equal(get("trace").attrs.points.split(" ")[i],(50+100*i)+","+(80-y[r][i]*7.5));
    assert.doesNotMatch(get("dots").innerHTML,/NaN|undefined|Infinity/);
    buttons[(i+2)%6].onclick();
    assert.equal(step.value,String(1+(i+2)%6));
  }
  buttons[0].onclick();
  for(let i=0;i<6;i++){
    assert.equal(get("result").textContent,fmt(y[r][i]));
    if(i<5)get("next").onclick();
  }
  for(let i=5;i>0;i--)get("prev").onclick();
  assert.equal(step.value,"1");
}
console.log("PASS six.html: 18 beat views, 3 decompositions, silent control, block swap, slider and stepping (simulated DOM).");
