/* Optional numerical smoke test. Does not need a browser or npm packages. */
const {readFileSync}=require('node:fs'),path=require('node:path'),vm=require('node:vm');
const check=require('node:assert/strict');
const file=f=>readFileSync(path.join(__dirname,f),'utf8');
const page=file("HARIGANE-13.html");
const tags=[...page.matchAll(/<(?:button|section|i|div|strong|select|p)\b[^>]*>/g)].map(([s])=>{
  const att=Object.fromEntries([...s.matchAll(/([\w-]+)="([^"]*)"/g)].map(m=>m.slice(1,3)));
  return {id:att.id,dataset:{tab:att['data-tab'],q:att['data-q']},style:{},
    value:att.id==='case'?'C':'',setAttribute:(k,x)=>att[k]=x,getAttribute:k=>att[k]};
});
const get=k=>{const a=tags.filter(x=>x.id===k);check.equal(a.length,1,k);return a[0]};
const pick=s=>tags.filter(x=>x.dataset[s]==null?false:true);
const env={document:{getElementById:get,querySelectorAll:s=>pick(s.slice(6,-1))}};
vm.runInNewContext(page.split('<script>')[1].split('</script>')[0]+
  ';globalThis.run={route,question,deg,read,weight,serial,I,J,C};',env);
const o=env.run;
check.equal(pick('tab').length,3);
for (const b of pick('tab')){
  b.onclick();
  for(const t of pick('tab'))check.equal(get('p'+t.dataset.tab).hidden,t!==b);
}
for(const sample of JSON.parse(file("context.json")).reversal.grid){
  for(const [id,sign] of [['rh',sample.H],['rg',sample.K]]) {
    const btn=get(id);
    if((btn.getAttribute('aria-pressed')==='true')!==(sign===-1))btn.onclick();
  }
  check.equal(Number(get("total").textContent.replace('−','-').replace("k","")),Number(sample.Y[2]));
}
const data=JSON.parse(file("results.json"));
check.equal(pick('q').length,3);
for(const b of pick('q')){
  b.onclick();
  const t=Number(b.dataset.q);
  for(const s of [1,-1]){
    const got=o.deg(o.question(s,t));
    const target=t===0?0:data.main.questions[+(s<0)].Q[+(t<0)].observed;
    check.ok(Math.abs(got-target)<1e-7);
    check.ok(get("qgrid").innerHTML.includes(Math.abs(target).toFixed(5)));
  }
}
for(const row of JSON.parse(file("ring/results.json")).runs){
  const k=row.input.slice(-1),m=row.replay_from_C_t1.join('');
  get("case").value=k;get("clamp").value=m;get("clamp").onchange();
  const v=o.route(o[k],row.input[0]==='-'?-1:1,m);
  const target=row.seat3_deg[3];
  check.ok(Math.abs(o.deg(v[3])-target)<1e-7);
  check.ok(get("rgrid").innerHTML.includes(target.toFixed(5)));
}
console.log('PASS page logic: 3 tabs, 4 reversals, 6 local answers, 24 ring trajectories.');
