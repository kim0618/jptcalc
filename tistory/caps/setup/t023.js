(() => { selectBrokerPropType('주택', document.querySelector('.seg-btn[onclick*="selectBrokerPropType(\'주택\'"]'));
 selectTradeType('월세', document.querySelector('.seg-btn[onclick*="selectTradeType(\'월세\'"]'));
 document.getElementById('deposit').value='1000'; document.getElementById('monthly-rent').value='50';
 document.getElementById('deposit').dispatchEvent(new Event('input',{bubbles:true})); document.getElementById('monthly-rent').dispatchEvent(new Event('input',{bubbles:true})); calcBrokerage();
 return [document.getElementById('b-rate').textContent, document.getElementById('b-max').textContent, document.getElementById('b-fee-vat').textContent].join(' | '); })()
