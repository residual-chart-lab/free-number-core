// Event and state test, no browser layout assumptions.
const fs=require('node:fs'), vm=require('node:vm'), assert=require('node:assert/strict');
const html=fs.readFileSync(__dirname+'/index.html','utf8');
const nodes=Object.fromEntries([...html.matchAll(/ id="(\w+)"/g)].map(m=>[m[1],{setAttribute(k,v){this[k]=v}}]));
nodes.kind.value='cancel';
vm.runInNewContext(html.split('<script>')[1].split('</script>')[0],{document:{getElementById(id){return nodes[id]}}});
function observe(which){
 nodes.kind.value=which;nodes.kind.onchange();
 assert.ok(!nodes.answer.textContent.includes('→'));
 let ys=[];
 for(const k of ['nat','sham','flip']){
  nodes[k].onclick();ys.push(nodes.y.textContent);
  assert.equal(nodes[k]['aria-pressed'],'true');
 }
 assert.match(nodes.answer.textContent,/隙間 1 と 3.*一致/);
 return [ys,nodes.rows.innerHTML];
}
const ref=observe('cancel');
assert.deepEqual(ref[0],['0 k','−6848/3 k','−13696/3 k']);
assert.deepEqual(observe('off')[0],['6880/3 k','0 k','−6880/3 k']);
assert.deepEqual(observe('imitate'),ref);
assert.ok(nodes.limit.textContent.includes('誤り'));
nodes.reset.onclick();assert.equal(nodes.kind.value,'cancel');
console.log('PASS page | 9 views, same-table control, reset (simulated DOM)');
