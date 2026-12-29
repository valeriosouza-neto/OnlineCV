(function(){
  const q=document.getElementById('pub-search'), type=document.getElementById('pub-type'), rank=document.getElementById('pub-rank'), year=document.getElementById('pub-year'), sort=document.getElementById('pub-sort'), body=document.getElementById('pub-body'), count=document.getElementById('pub-count'), empty=document.getElementById('pub-empty');
  if(!q||!body)return;
  const rows=Array.from(body.querySelectorAll('tr'));
  function render(){
    const term=q.value.trim().toLocaleLowerCase(), t=type.value, r=rank.value, y=year.value;
    const sorted=rows.slice().sort((a,b)=>{
      if(sort.value==='oldest')return +a.dataset.year-+b.dataset.year || +a.dataset.id-+b.dataset.id;
      if(sort.value==='rank')return +a.dataset.rankOrder-+b.dataset.rankOrder || +b.dataset.year-+a.dataset.year || +a.dataset.id-+b.dataset.id;
      return +b.dataset.year-+a.dataset.year || +a.dataset.id-+b.dataset.id;
    });
    let n=0;
    sorted.forEach(el=>{
      const match=(!term||el.textContent.toLocaleLowerCase().includes(term))&&(!t||el.dataset.type===t)&&(!r||(r==='A/A*' ? ['A','A*'].includes(el.dataset.rank):el.dataset.rank===r))&&(!y||el.dataset.year===y);
      el.hidden=!match;if(match)n++;body.appendChild(el);
    });
    count.textContent=n+' of '+rows.length+' outputs';empty.style.display=n?'none':'block';
  }
  [q,type,rank,year,sort].forEach(el=>el.addEventListener(el===q?'input':'change',render));render();
})();
