
function renderTable(el, rows){
  const tbody = el.querySelector('tbody'); tbody.innerHTML='';
  rows.forEach(r=>{
    const tr=document.createElement('tr');
    r.forEach(c=>{const td=document.createElement('td'); td.innerHTML=c; tr.appendChild(td);});
    tbody.appendChild(tr);
  });
}
function exportCSV(rows, filename='report.csv'){
  let csv = rows.map(r=>r.join(',')).join('\n');
  let blob = new Blob([csv],{type:'text/csv'});
  let a = document.createElement('a'); a.href=URL.createObjectURL(blob); a.download=filename; a.click();
}
