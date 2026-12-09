(() => { const S=(id,v)=>{const e=document.getElementById(id); e.value=v; e.dispatchEvent(new Event('input',{bubbles:true}));};
 S('ye-salary','5000'); S('ye-credit','1200'); S('ye-debit','600'); S('ye-protect','80'); S('ye-medsp','250'); S('ye-saving','300'); S('ye-rent','540'); ['ye-credit','ye-protect','ye-medsp','ye-rent'].forEach(i=>{const d=document.getElementById(i).closest('details'); if(d) d.open=true;}); calcYE();
 return [document.getElementById('ye-r-main').textContent, document.getElementById('ye-r-sub').textContent].join(' | '); })()
