(() => {
  const root=document.documentElement, theme=document.getElementById('theme-toggle');
  function sync(){const dark=root.dataset.theme==='dark';theme.textContent=dark?'Light':'Dark';theme.setAttribute('aria-label',dark?'Switch to light mode':'Switch to dark mode');}
  sync();
  theme.addEventListener('click',()=>{root.dataset.theme=root.dataset.theme==='dark'?'light':'dark';try{localStorage.setItem('portfolio-theme',root.dataset.theme)}catch{}sync()});
  const gallery=document.getElementById('gallery');
  if(!gallery)return;
  const search=document.getElementById('project-search'), type=document.getElementById('project-type'), sort=document.getElementById('sort');
  const cards=[...gallery.querySelectorAll('.project-card')], count=document.getElementById('count'), empty=document.getElementById('filter-empty');
  const chips=[...document.querySelectorAll('.domain-chip')];
  let domain='';
  function update(){
    const terms=search.value.trim().toLowerCase().split(/\s+/).filter(Boolean);
    let visible=0;
    cards.sort((a,b)=>sort.value==='alpha'?a.dataset.title.localeCompare(b.dataset.title):sort.value==='oldest'?a.dataset.date.localeCompare(b.dataset.date):b.dataset.date.localeCompare(a.dataset.date));
    for(const card of cards){
      const matchesDomain=!domain||JSON.parse(card.dataset.domains).includes(domain);
      const matchesType=!type.value||card.dataset.type===type.value;
      const haystack=(card.textContent+' '+card.dataset.keywords+' '+card.dataset.type).toLowerCase();
      card.hidden=!(matchesDomain&&matchesType&&terms.every(t=>haystack.includes(t)));
      if(!card.hidden)visible++;
      gallery.appendChild(card);
    }
    count.textContent=visible+' of '+cards.length+' '+(cards.length===1?'project':'projects');
    empty.hidden=visible!==0;
  }
  for(const chip of chips)chip.addEventListener('click',()=>{
    domain=chip.dataset.domain;
    for(const other of chips)other.setAttribute('aria-pressed',String(other===chip));
    update();
  });
  search.addEventListener('input',update);
  type.addEventListener('change',update);
  sort.addEventListener('change',update);
  update();
})();

(() => {
  document.querySelectorAll('[data-demo]').forEach(demo => {
    const tabs=[...demo.querySelectorAll('[role=tab]')];
    const activate=tab=>{
      tabs.forEach(t=>{const active=t===tab;t.setAttribute('aria-selected',String(active));t.tabIndex=active?0:-1});
      demo.querySelectorAll('[data-panel]').forEach(p=>p.hidden=p.dataset.panel!==tab.dataset.view);
    };
    tabs.forEach((t,i)=>{
      t.addEventListener('click',()=>activate(t));
      t.addEventListener('keydown',event=>{
        let target;
        if(event.key==='ArrowRight')target=tabs[(i+1)%tabs.length];
        if(event.key==='ArrowLeft')target=tabs[(i+tabs.length-1)%tabs.length];
        if(event.key==='Home')target=tabs[0];
        if(event.key==='End')target=tabs[tabs.length-1];
        if(target){event.preventDefault();activate(target);target.focus()}
      });
    });
    const mode=demo.querySelector('[data-mode]');
    if(mode)mode.addEventListener('change',()=>demo.querySelectorAll('[data-variant]').forEach(p=>p.hidden=p.dataset.variant!==mode.value));
  });
})();

(() => {
  const links = [...document.querySelectorAll('[data-image-zoom]')];
  if (!links.length || !('HTMLDialogElement' in window)) return;
  const dialog = document.createElement('dialog');
  dialog.className = 'image-dialog';
  dialog.setAttribute('aria-label','Enlarged project image');
  dialog.innerHTML = '<div class="zoom-controls"><span></span><button type="button" data-full aria-pressed="false">Full size</button><button type="button" data-close>Close</button></div><div class="zoom-viewport"><img alt=""></div>';
  document.body.append(dialog);
  const viewport = dialog.querySelector('.zoom-viewport');
  const image = viewport.querySelector('img');
  const full = dialog.querySelector('[data-full]');
  let opener;
  function reset() {
    viewport.classList.remove('full');
    full.textContent = 'Full size';
    full.setAttribute('aria-pressed','false');
    viewport.scrollTop = viewport.scrollLeft = 0;
  }
  for (const link of links) link.addEventListener('click', event => {
    if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    opener = link;
    reset();
    image.src = link.href;
    image.alt = link.querySelector('img').alt;
    dialog.querySelector('span').textContent = image.alt;
    dialog.showModal();
    dialog.querySelector('[data-close]').focus();
  });
  full.addEventListener('click', () => {
    const expanded = viewport.classList.toggle('full');
    full.setAttribute('aria-pressed',String(expanded));
    full.textContent = expanded ? 'Fit to window' : 'Full size';
  });
  dialog.querySelector('[data-close]').addEventListener('click', () => dialog.close());
  dialog.addEventListener('click', event => { if (event.target === dialog) dialog.close(); });
  dialog.addEventListener('close', () => { reset(); opener?.focus(); image.removeAttribute('src'); });
})();
