const rules=[
 ['R1','accept clear confident approved batch queue','Queue the digit as a draft. Verify the batch before export.'],
 ['R2','review uncertain ambiguous low confidence unclear','Hold the field for a second reading. Compare the two leading candidates.'],
 ['R3','override conflict mismatch expected different discrepancy','Pause the batch. Check the original slip against the expected value.'],
 ['R4','blank empty missing rescan invalid','Request a fresh scan with one centered digit.']
];
function readDigit(x){
 if(x.length!==64||x.some(v=>!Number.isFinite(v)||v<0||v>1))throw Error('Invalid pixels');
 let a=x;
 MODEL.weights.forEach((w,i)=>{
 a=MODEL.bias[i].map((b,j)=>a.reduce((s,v,k)=>s+v*w[k][j],b));
 if(i===0)a=a.map(v=>Math.max(0,v))
 });
 let e=a.map(v=>Math.exp(v-Math.max(...a)));
 return e.map(v=>v/e.reduce((s,t)=>s+t)).map((p,k)=>({p,k})).sort((a,b)=>b.p-a.p)
}
function retrieve(text){
 let terms=new Set(text.toLowerCase().match(/[a-z]+/g)||[]);
 return rules.map(([id,keys,body])=>({id,body,score:keys.split(' ').filter(w=>terms.has(w)).length})).sort((a,b)=>b.score-a.score)
}
function review(x,expected='',question=''){
 const rank=readDigit(x),top=rank[0];
 const route=x.reduce((a,b)=>a+b)<2?'blank':expected!==''&&Number(expected)!==top.k?'conflict':top.p<MODEL.threshold?'review':'accept';
 const evidence=retrieve(route)[0],extra=retrieve(question)[0];
 const answer=route==='blank'?'No readable digit.':('Candidate '+top.k+' • '+(top.p*100).toFixed(2)+'% confidence.');
 return {rank,route,evidence,answer:answer+' '+evidence.body+' ['+evidence.id+']',related:extra.score&&extra.id!==evidence.id?extra:null}
}
