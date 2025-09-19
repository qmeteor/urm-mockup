
// helpers
window.renderTable = function(el, rows){
  const tbody = el.querySelector('tbody'); tbody.innerHTML='';
  rows.forEach(r=>{
    const tr=document.createElement('tr');
    r.forEach(c=>{const td=document.createElement('td'); td.innerHTML=c; tr.appendChild(td);});
    tbody.appendChild(tr);
  });
};
function toast(msg){
  let t=document.querySelector('.toast'); if(!t){ t=document.createElement('div'); t.className='toast'; document.body.appendChild(t); }
  t.textContent=msg; requestAnimationFrame(()=>{ t.classList.add('show'); setTimeout(()=>t.classList.remove('show'), 1400); });
}
function qs(k){ const u = new URL(location.href); return u.searchParams.get(k); }
