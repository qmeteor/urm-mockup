
// shared helpers + status/assignment store
const KEY_STATUS='req-1021-status';
const KEY_ASSIGN='req-1021-assignments';
const NEED=3;
if(!localStorage.getItem(KEY_STATUS)) localStorage.setItem(KEY_STATUS, 'Open');
if(!localStorage.getItem(KEY_ASSIGN)) localStorage.setItem(KEY_ASSIGN, JSON.stringify([]));

const getStatus = ()=> localStorage.getItem(KEY_STATUS) || 'Open';
const setStatus = (s)=> { localStorage.setItem(KEY_STATUS, s); toast(`Status set to ${s}`); };
const getAssigned = ()=> JSON.parse(localStorage.getItem(KEY_ASSIGN) || '[]');
const setAssigned = (arr)=> { localStorage.setItem(KEY_ASSIGN, JSON.stringify(arr)); };

window.renderTable = function(el, rows){
  const tbody = el.querySelector('tbody'); tbody.innerHTML='';
  rows.forEach(r=>{
    const tr=document.createElement('tr');
    r.forEach(c=>{const td=document.createElement('td'); td.innerHTML=c; tr.appendChild(td);});
    tbody.appendChild(tr);
  });
};

// toast
function toast(msg){
  let t=document.querySelector('.toast'); if(!t){ t=document.createElement('div'); t.className='toast'; document.body.appendChild(t); }
  t.textContent=msg; requestAnimationFrame(()=>{ t.classList.add('show'); setTimeout(()=>t.classList.remove('show'), 1400); });
}

// Utilities for selection in tables
function enableRowSelection(tableId){
  const tbl=document.getElementById(tableId);
  tbl.addEventListener('click', (e)=>{
    const tr=e.target.closest('tr'); if(!tr || tr.parentElement.tagName!=='TBODY') return;
    tr.classList.toggle('selected');
  });
}

function readSelectedNames(tableId, colIndex){
  return [...document.querySelectorAll(`#${tableId} tbody tr.selected`)].map(tr => tr.children[colIndex].innerText);
}

// Sync simple status tags if present
function syncStatusTags(){
  const s=getStatus();
  document.querySelectorAll('[data-status-tag]').forEach(tag=>{
    tag.textContent=s;
    tag.classList.remove('ok','warn');
    if(s==='Matching') tag.classList.add('warn');
    if(s==='Filled') tag.classList.add('ok');
  });
}
window.addEventListener('DOMContentLoaded', syncStatusTags);
