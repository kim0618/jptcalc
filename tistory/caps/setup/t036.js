(() => {
  const R = Date; const FIX = new R(2027, 0, 8, 9, 0, 0).getTime();
  window.Date = class extends R { constructor(...a) { if (a.length) super(...a); else super(FIX); } static now() { return FIX; } };
  document.getElementById('dday-title').value = '올해 마지막 날';
  const t = document.getElementById('dday-target'); if (t._flatpickr) t._flatpickr.setDate('2027-12-31', true); t.value = '2027-12-31';
  calcDday();
  return document.getElementById('dday-result').innerText.replace(/\s+/g, ' ').slice(0, 600);
})()
