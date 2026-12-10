(() => { const S=(id,v)=>{document.getElementById(id).value=v;}; [['rt-start-y',2026],['rt-start-m',1],['rt-start-d',5],['rt-end-y',2027],['rt-end-m',1],['rt-end-d',5],['rt-monthly','300'],['rt-bonus',''],['rt-ordinary','']].forEach(([i,v])=>S(i,v)); calc();
 return ['rt-amount','rt-daily','rt-ordinary-out','rt-30days','rt-period'].map(i=>document.getElementById(i).textContent).join(' | '); })()
