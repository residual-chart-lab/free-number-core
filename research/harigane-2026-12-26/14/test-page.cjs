/* Optional offline smoke tests: page scripts with minimal DOM doubles, no browser. */
const assert=require("node:assert/strict"), fs=require("node:fs"), vm=require("node:vm"), path=require("node:path");
const read=f=>fs.readFileSync(path.join(__dirname,f),"utf8");
function page(file){
  const body=read(file), tags=[...body.matchAll(/<[a-z][a-z0-9]*\b[^>]*>/gi)].map(([t])=>{
    const attr=Object.fromEntries([...t.matchAll(/([\w-]+)="([^"]*)"/g)].map(m=>m.slice(1,3)));
    const dataset=Object.fromEntries(Object.entries(attr).filter(([k])=>k.startsWith('data-')).map(([k,v])=>[k.slice(5),v]));
    return {id:attr.id,dataset,value:attr.value||'',setAttribute:(k,v)=>attr[k]=v,getAttribute:k=>attr[k]};
  });
  function get(k){const a=tags.filter(x=>x.id===k);assert.equal(a.length,1,k);return a[0]}
  const all=s=>tags.filter(x=>x.dataset[s.slice(6,-1)]!=null);
  vm.runInNewContext(body.split("<script>")[1].split("</script>")[0],{document:{getElementById:get,querySelectorAll:all}});
  function click(key,v){all("[data-"+key+"]").find(x=>x.dataset[key]===String(v)).onclick()}
  return {get,click};
}
const g=JSON.parse(read('gaps.json')),p=JSON.parse(read('reader.json'));
const {get,click}=page("HARIGANE-14.html");
const fmt=n=>String(n).replace('-','−');
assert.equal(get('after').textContent,'16');
get('single').onclick();assert.equal(get('after').textContent,'0');
get('restore').onclick();get('flip').onclick();assert.equal(get('after').textContent,'0');
for(const [k,r] of g.memory.entries()){
  click("branch",k);
  let hits=0;
  for(let i=0;i<12;i++){
    get("ask").value=String(i);get("ask").onchange();
    const curve=[...get("trace").innerHTML.matchAll(/<div>([^<]+)<i/g)].map(m=>m[1]);
    assert.deepEqual(curve,r.traces[i].map(fmt));
    for(let j=0;j<12;j++){
      get("tail").value=String(j);get("tail").onchange();
      assert.equal(get("after").textContent,fmt(r.ordered[i][j]));
      assert.equal(get("before").textContent,"0");
      hits+=Number(get("after").textContent!=="0");
    }
  }
  assert.equal(hits,8*k);
  assert.ok(get("count").textContent.includes(" "+hits+" 組"));
}
for(const n of [5,6,7]){
  click("n",n);
  const got=[...get("seven").innerHTML.matchAll(/<td>([^<]+)<\/td>/g)].map(m=>m[1]);
  const expect=g.seven.flatMap(r=>{
    const row=r.prefixes[n-1];
    return [row.ask_four_at_two,row.responses_k[5][3]].map(fmt);
  });
  assert.deepEqual(got,expect);
}
for(const t of [1,2]){
  click("phase",t);
  const got=[...get("matrix").innerHTML.matchAll(/<td[^>]*>([^<]+)<\/td>/g)].map(m=>+(m[1]==="同じ"));
  assert.deepEqual(got,t===1?Array(12).fill(0):p.examples.flatMap(x=>x.two_letter));
}
console.log("PASS browser logic: 288 ordered trials, 24 traces, seven-mark replay, 24 future comparisons.");
const ring=page("ring/six.html");
for(const [s,opt,first,second] of [
    ["A","base","000000","012100"],["B","base","121000","012100"],
    ["B","plus","000000","000000"],["B","minus","121000","011000"],
    ["C","base","121000","000121"],["C","plus","000000","000121"]]){
  ring.click("set",s);const preset=ring.get("preset");preset.value=opt;preset.onchange();
  for(let t=0;t<=8;t++){
    const el=ring.get("time");el.value=String(t);el.oninput();
    assert.equal(ring.get("digits").textContent,[first,second][t]||"000000");
    assert.ok(!/NaN|undefined|Infinity/.test(ring.get("ring").innerHTML));
  }
}
console.log("PASS six seats: 54 views in simulated DOM.");
