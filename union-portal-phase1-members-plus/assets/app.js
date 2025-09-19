
// tiny helpers
window.renderTable = function(el, rows){
  const tbody = el.querySelector('tbody'); tbody.innerHTML='';
  rows.forEach(r=>{
    const tr=document.createElement('tr');
    r.forEach(c=>{const td=document.createElement('td'); td.innerHTML=c; tr.appendChild(td);});
    tbody.appendChild(tr);
  });
};

document.addEventListener('click', (e)=>{
  const t=e.target.closest('[data-tab]'); if(!t) return;
  const group=t.closest('.tabs'); const key=t.dataset.tab;
  group.querySelectorAll('.tab').forEach(el=>el.classList.toggle('active', el===t));
  const panes=group.nextElementSibling;
  panes.querySelectorAll('.pane').forEach(p=>p.classList.toggle('active', p.dataset.pane===key));
});
