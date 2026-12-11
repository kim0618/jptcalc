const p = await openTab('https://blog.naver.com/jptcalc?Redirect=Write&');
await p.waitForTimeout(8000);
const fl = p.frameLocator('#mainFrame');
const cancel = fl.locator('.se-popup-button-cancel');
if (await cancel.count()) await cancel.first().click();
await fl.locator('button[class*=reserve_btn]').first().click();
await p.waitForTimeout(1500);
console.log('LIST', JSON.stringify(await fl.locator('li[class*=item__]').evaluateAll(es => es.map(e => e.innerText.replace(/\s+/g, ' ').trim()).filter(t => /2026\./.test(t)))));
