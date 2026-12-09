(() => { setMode('l2s', document.querySelectorAll('.mode-btn')[1]); const S=(id,v)=>{document.getElementById(id).value=v;};
 S('in-y','1988'); S('in-m','3'); S('in-d','30'); document.getElementById('in-leap').checked=false; calc();
 return [document.getElementById('r-main').textContent, document.getElementById('r-sub').textContent, document.getElementById('r-years').textContent.replace(/\s+/g,' ')].join(' | '); })()
