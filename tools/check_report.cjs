const fs = require('node:fs'), assert=require('node:assert/strict'), vm = require('node:vm');
const h=fs.readFileSync(process.argv[2] || require('node:path').resolve(__dirname,'..','index.html'),'utf8');
const cells = {};
for(const match of h.matchAll(/ id="([^"]+)"/g)){
 const key=match[1];
 assert(!(key in cells),'duplicate id '+key);
 cells[key]={options:[],rows:[],setAttribute(k,v){this[k]=v},
             insertRow(){const row={cells:[],insertCell(){this.cells.push({});return this.cells.at(-1)}};
                    this.rows.push(row);return row},add(o){this.options.push(o)}};
}
const document={getElementById:key=>cells[key],querySelector:sel=>({innerHTML:'<svg></svg>'})};
const js = h.slice(h.lastIndexOf('<script>')+8,h.lastIndexOf('</script>'));
vm.runInNewContext(js,{document,Option:function(label,i){this.text=label;this.value=i}});
assert.equal(cells.n.textContent,673);
assert(cells.legend.innerHTML.includes('478 (71.0%)'));
assert.equal(cells.result.textContent,'$19.23 below');
cells.burst.onclick();
assert.equal(cells.n.textContent,8);
assert.equal(cells.burst['aria-pressed'],true);
assert.equal(cells.topics.innerHTML.match(/37.5%/g).length,2);
assert(cells.legend.innerHTML.includes('100.0%'));
cells.all.onclick();
assert.equal(cells.n.textContent,673);
assert.equal(cells.all['aria-pressed'],true);
assert.equal(cells.day.options.length,14);
assert.equal(cells['day-table'].rows.length,14);
for(let i=0;i<14;i++){
 cells.day.value=String(i);cells.day.onchange();
 assert.equal(cells.result.textContent,i===7?'$19.23 below':i>10?'Forecast only':'Inside range');
 if(i===7) assert.equal(cells.actual.textContent,'$10,452.73');
 if(i>10)assert.equal(cells.actual.textContent,'Unavailable');
 assert.equal(cells.actual.textContent,cells['day-table'].rows[i].cells[4].textContent);
}
console.log("Offline interaction tests passed for both review groups, all 14 forecast dates and the data table.");
for(let n=2;n<=9;n++){
  cells.threshold.value=String(n);
  cells.threshold.onchange();
  assert.equal(cells.early.textContent,n===2?'Qualifies':'Below threshold');
  assert.equal(cells.late.textContent,n<=8?'Qualifies':'Below threshold');
  assert(cells.scenario.textContent.includes(n===2?'ongoing':n<=8?'15 minutes':'Neither'));
}
for (const [i,label] of [[6,'$459.16 above'],[7,'$618.04 below'],[13,'Unavailable']]){
  cells.day.value=String(i);cells.day.onchange();assert.equal(cells.gap.textContent,label);
}
assert.equal(cells['early-time'].textContent,'2:22 pm ET · 2 ratings');
assert.equal(cells['late-time'].textContent,'2:37 pm ET · 8 ratings');
assert(h.includes('$3,966,591.67')&&h.includes('$3,824.75')&&h.includes('$1,460.65'));
console.log('All eight thresholds, both checkpoints and signed dollar gaps passed.');
