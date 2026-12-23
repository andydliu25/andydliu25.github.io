(() => {
  const root=document.documentElement, theme=document.getElementById('theme-toggle');
  function sync(){const dark=root.dataset.theme==='dark';theme.textContent=dark?'Light':'Dark';theme.setAttribute('aria-label',dark?'Switch to light mode':'Switch to dark mode');}
  sync();
  theme.addEventListener('click',()=>{root.dataset.theme=root.dataset.theme==='dark'?'light':'dark';try{localStorage.setItem('portfolio-theme',root.dataset.theme)}catch{}sync()});
  const menu=document.getElementById('menu-toggle'), nav=document.getElementById('navlinks');
  menu.addEventListener('click',()=>{const open=nav.classList.toggle('open');menu.setAttribute('aria-expanded',String(open));menu.textContent=open?'Close':'Menu'});
  const domain=document.getElementById('domain'), sort=document.getElementById('sort'), gallery=document.getElementById('gallery');
  if(!gallery)return;
  const cards=[...gallery.querySelectorAll('.project-card')], count=document.getElementById('count'), empty=document.getElementById('filter-empty');
  function update(){let visible=0;const selected=domain.value;cards.sort((a,b)=>sort.value==='oldest'?a.dataset.date.localeCompare(b.dataset.date):b.dataset.date.localeCompare(a.dataset.date)).forEach(card=>{card.hidden=!!selected&&card.dataset.domain!==selected;if(!card.hidden)visible++;gallery.appendChild(card)});count.textContent=visible+' '+(visible===1?'project':'projects');empty.hidden=visible!==0}
  domain.addEventListener('change',update);sort.addEventListener('change',update);update();
})();
