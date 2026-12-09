(() => { [['tc',195],['ldl',111],['hdl',38],['tg',230]].forEach(([k,v])=>{const e=document.getElementById('hc-'+k); e.value=v; e.dispatchEvent(new Event('input',{bubbles:true}));}); calcCheckup();
 return document.getElementById('hc-sum').textContent; })()
