const catalog = document.querySelector("[data-catalog]");
const readingRoute = document.querySelector('[data-reading-route]');
// Eventos de GA4. gtag.js no lee los objetos {event: …} que se meten en el dataLayer (eso solo lo hace
// Google Tag Manager), así que el evento se envía con gtag('event', …). sync-biblioteca.js usa window.bibliotecaTrack.
const track = (name, detail = {}) => {
  try { if (typeof window.gtag === 'function') window.gtag('event', name, detail); } catch {}
  window.dispatchEvent(new CustomEvent('biblioteca:analytics', { detail: { event: name, ...detail, ts: Date.now() } }));
};
window.bibliotecaTrack = track;

// Clics en Amazon (afiliados), descargas de PDF/EPUB y capítulos leídos hasta el final.
document.addEventListener('click', (event) => {
  const link = event.target.closest?.('a[href]');
  if (!link) return;
  const book = location.pathname.split('/').filter(Boolean)[location.pathname.startsWith('/leer/') ? 1 : 0] || '';
  if (/(^|\.)amazon\./.test(link.hostname)) {
    const placement = link.closest('.paper-box') ? 'recuadro_papel' : link.closest('.book-detail') ? 'botones_ficha'
      : link.closest('.reader-article') ? 'lector' : 'texto';
    track('affiliate_click', { store: link.hostname.replace(/^www\./, ''), placement, book, link_text: link.textContent.trim().slice(0, 80) });
  } else if (/\.(pdf|epub)$/i.test(link.pathname)) {
    track('book_download', { file_extension: link.pathname.split('.').pop().toLowerCase(), book, file_name: link.pathname.split('/').pop() });
  }
}, true);
;(() => {
  // Capítulo terminado: en lectura continua, al ver los botones de capítulo; en modo libro, lector-libro.js
  // llama a bibliotecaChapterComplete al llegar a la última página. Una vez por página vista.
  const pager = document.querySelector('.reader-article .chapter-pager');
  if (!pager) return;
  const [, , book = '', chapter = ''] = location.pathname.split('/');
  let sent = false;
  window.bibliotecaChapterComplete = (mode) => {
    if (sent) return;
    sent = true;
    track('chapter_complete', { book, chapter, mode });
  };
  if (!('IntersectionObserver' in window)) return;
  const observer = new IntersectionObserver((entries) => {
    if (!entries.some((entry) => entry.isIntersecting)) return;
    observer.disconnect();
    window.bibliotecaChapterComplete('continua');
  });
  observer.observe(pager);
})();
if (readingRoute) {
  const key = 'biblioteca.route.intro-filosofia.v1';
  const steps = [...readingRoute.querySelectorAll('[data-route-step]')];
  const progress = readingRoute.querySelector('[data-route-progress]');
  const complete = readingRoute.querySelector('[data-complete-route]');
  let done = [];
  try { done = JSON.parse(localStorage.getItem(key) || '[]'); } catch {}
  const render = () => {
    steps.forEach((step, index) => {
      const active = done.includes(index);
      step.classList.toggle('is-complete', active);
      step.setAttribute('aria-pressed', String(active));
    });
    if (progress) progress.textContent = `${done.length} de ${steps.length} etapas completadas`;
    if (complete) complete.textContent = done.length === steps.length ? 'Ruta completada ✓' : 'Marcar ruta como completada';
  };
  steps.forEach((step, index) => step.addEventListener('click', () => {
    done = done.includes(index) ? done.filter(value => value !== index) : [...done, index].sort((a,b) => a-b);
    try { localStorage.setItem(key, JSON.stringify(done)); window.dispatchEvent(new Event('biblioteca:local-change')); } catch {}
    track('reading_route_step', { route: 'intro-filosofia', step: index, completed: done.includes(index) });
    render();
  }));
  complete?.addEventListener('click', () => {
    done = steps.map((_, index) => index);
    try { localStorage.setItem(key, JSON.stringify(done)); window.dispatchEvent(new Event('biblioteca:local-change')); } catch {}
    track('reading_route_completed', { route: 'intro-filosofia', steps: steps.length });
    render();
  });
  render();
}
const dashboardRoute = document.querySelector('[data-dashboard-route]');
if (dashboardRoute) {
  let done = [];
  try { done = JSON.parse(localStorage.getItem('biblioteca.route.intro-filosofia.v1') || '[]'); } catch {}
  const copy = dashboardRoute.querySelector('[data-dashboard-progress]');
  if (copy) copy.textContent = done.length ? `${done.length} de 5 etapas completadas. ${done.length < 5 ? 'Tu siguiente paso está listo.' : 'Ruta completada; descubre otra colección.'}` : 'Todavía no has empezado. La primera etapa dura unos minutos.';
}

if (catalog) {
  const form = catalog.querySelector("form");
  const search = form.elements.q;
  const clearBtn = form.querySelector("[data-clear-search]");
  const genreSelect = catalog.querySelector('select[name="genero"], select[name="tema"]');
  const langSelect = catalog.querySelector('select[name="idioma"]');
  const sortSelect = catalog.querySelector('select[name="orden"]');
  const facetsBar = catalog.querySelector(".catalog-facets");
  const typeTabs = [...catalog.querySelectorAll("[data-type-tab]")];
  const quickBtns = [...catalog.querySelectorAll("[data-quick-query]")];
  const activeBox = catalog.querySelector("[data-active-filters]");
  const resetBtn = catalog.querySelector("[data-reset-filters]");
  const grid = catalog.querySelector(".catalog-grid");
  const status = catalog.querySelector("[data-status]");
  const more = catalog.querySelector("[data-more]");
  const normalize = (value) => String(value || "").normalize("NFD").replace(/\p{M}/gu, "").toLocaleLowerCase("es");

  const items = [...catalog.querySelectorAll("[data-search]")].map((element, index) => ({
    element,
    idx: Number(element.dataset.idx ?? index),
    type: element.dataset.type || "libro",
    genres: (element.dataset.genres || element.dataset.category || "").split(/\s+/).filter(Boolean),
    lang: element.dataset.lang || "es",
    online: element.dataset.online === "true",
    pdf: element.dataset.pdf === "true",
    epub: element.dataset.epub === "true",
    title: element.dataset.title || "",
    author: element.dataset.author || "",
    text: normalize(element.dataset.search),
  }));

  const params = new URLSearchParams(location.search);
  let activeType = params.get("tipo") || (params.get("scope") === "pdf" ? "libro" : "all");
  search.value = params.get("q") || "";
  if (genreSelect && params.get("genero")) genreSelect.value = params.get("genero");
  if (langSelect && params.get("idioma")) langSelect.value = params.get("idioma");
  if (sortSelect && params.get("orden")) sortSelect.value = params.get("orden");

  const batch = 24;
  let limit = batch;
  let currentSort = "";

  const renderActiveChips = () => {
    if (!activeBox) return;
    activeBox.replaceChildren();
    const chips = [];
    if (search.value.trim()) chips.push([`Búsqueda: «${search.value.trim()}»`, () => { search.value = ""; }]);
    if (activeType !== "all") {
      const lbl = typeTabs.find((b) => b.dataset.typeTab === activeType)?.textContent.replace(/\s*\(\d+\)/, "") || activeType;
      chips.push([lbl, () => { activeType = "all"; }]);
    }
    if (genreSelect?.value) chips.push([genreSelect.selectedOptions[0]?.textContent.replace(/\s*\(\d+\)/, "") || genreSelect.value, () => { genreSelect.value = ""; }]);
    if (langSelect?.value) chips.push([langSelect.selectedOptions[0]?.textContent || langSelect.value, () => { langSelect.value = ""; }]);
    activeBox.hidden = chips.length === 0;
    for (const [label, onClear] of chips) {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "filter-chip";
      btn.textContent = `${label} ×`;
      btn.addEventListener("click", () => { onClear(); refresh(); });
      activeBox.append(btn);
    }
  };

  function update() {
    const sortMode = sortSelect?.value || "destacados";
    if (grid && sortMode !== currentSort) {
      currentSort = sortMode;
      const ordered = [...items].sort((a, b) => {
        if (sortMode === "titulo") return a.title.localeCompare(b.title, "es");
        if (sortMode === "autor") return a.author.localeCompare(b.author, "es") || a.title.localeCompare(b.title, "es");
        return a.idx - b.idx;
      });
      for (const it of ordered) grid.append(it.element);
    }

    typeTabs.forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.typeTab === activeType)));
    if (clearBtn) clearBtn.hidden = !search.value.trim();

    const words = normalize(search.value.trim()).split(/\s+/).filter(Boolean);
    const gVal = genreSelect?.value || "";
    const lVal = langSelect?.value || "";

    let matches = 0;
    const orderedElements = grid ? [...grid.children] : items.map((i) => i.element);
    const byEl = new Map(items.map((i) => [i.element, i]));
    for (const el of orderedElements) {
      const item = byEl.get(el);
      if (!item) continue;
      const matchType =
        activeType === "all" ||
        (activeType === "online" && item.type === "libro" && item.online) ||
        item.type === activeType;
      const matchGenre = !gVal || item.genres.includes(gVal);
      const matchLang = !lVal || item.lang === lVal;
      const matchWords = words.every((w) => item.text.includes(w));
      const match = matchType && matchGenre && matchLang && matchWords;
      if (match) matches++;
      el.hidden = !match || matches > limit;
    }

    const shown = Math.min(matches, limit);
    status.textContent = matches ? `Mostrando ${shown} de ${matches} resultados` : "Sin resultados. Prueba otro término o quita algún filtro.";
    if (more) more.hidden = matches <= limit;
    renderActiveChips();
  }

  const refresh = () => { limit = batch; update(); };
  form.hidden = false;
  if (facetsBar) facetsBar.hidden = false;
  form.addEventListener("submit", (event) => { event.preventDefault(); refresh(); });
  search.addEventListener("input", refresh);
  clearBtn?.addEventListener("click", () => { search.value = ""; search.focus(); refresh(); });
  genreSelect?.addEventListener("change", refresh);
  langSelect?.addEventListener("change", refresh);
  sortSelect?.addEventListener("change", refresh);
  typeTabs.forEach((b) => b.addEventListener("click", () => { activeType = b.dataset.typeTab; refresh(); }));
  quickBtns.forEach((b) => b.addEventListener("click", () => { search.value = b.dataset.quickQuery; activeType = "all"; if (genreSelect) genreSelect.value = ""; if (langSelect) langSelect.value = ""; refresh(); search.focus(); }));
  resetBtn?.addEventListener("click", () => { search.value = ""; activeType = "all"; if (genreSelect) genreSelect.value = ""; if (langSelect) langSelect.value = ""; if (sortSelect) sortSelect.value = "destacados"; refresh(); });
  more?.addEventListener("click", () => { limit += batch; update(); });
  update();
  if (location.hash === "#buscar") search.focus();
}

// Filtros locales y paginación en las páginas de /libros-pdf-gratis/, géneros, idiomas y autores.
for (const listing of document.querySelectorAll("[data-shelf-listing]")) {
  const filters = listing.querySelector("[data-shelf-filters]");
  const grid = listing.querySelector(".book-grid");
  if (!grid) continue;
  const pills = [...listing.querySelectorAll("[data-shelf-filter]")];
  const query = listing.querySelector("[data-shelf-query]");
  const status = listing.querySelector("[data-shelf-status]");
  const moreBtn = listing.querySelector("[data-shelf-more]");
  const normalize = (v) => String(v || "").normalize("NFD").replace(/\p{M}/gu, "").toLocaleLowerCase("es");
  const cards = [...grid.children].map((el) => ({
    el,
    search: normalize(el.dataset.search || el.textContent),
    genres: (el.dataset.genres || "").split(/\s+/).filter(Boolean),
    online: el.dataset.online === "true",
    pdf: el.dataset.pdf === "true",
    epub: el.dataset.epub === "true",
    origin: el.dataset.origin || "",
  }));
  const batch = 36;
  let limit = batch;
  let active = "all";
  if (filters) filters.hidden = false;

  const renderShelf = () => {
    const words = normalize(query?.value.trim() || "").split(/\s+/).filter(Boolean);
    let matches = 0;
    for (const c of cards) {
      const okFilter =
        active === "all" ||
        (active === "online" && c.online) ||
        (active === "pdf" && c.pdf) ||
        (active === "epub" && c.epub) ||
        (active === "original" && c.origin === "original") ||
        (active === "traducido" && c.origin === "traducido") ||
        c.genres.includes(active);
      const okWords = words.every((w) => c.search.includes(w));
      const match = okFilter && okWords;
      if (match) matches++;
      c.el.hidden = !match || (moreBtn ? matches > limit : false);
    }
    pills.forEach((p) => p.setAttribute("aria-pressed", String(p.dataset.shelfFilter === active)));
    if (status) {
      const shown = moreBtn ? Math.min(matches, limit) : matches;
      status.textContent = matches ? `Mostrando ${shown} de ${matches}` : "Sin coincidencias";
    }
    if (moreBtn) moreBtn.hidden = matches <= limit;
  };
  pills.forEach((p) => p.addEventListener("click", () => { active = p.dataset.shelfFilter; limit = batch; renderShelf(); }));
  query?.addEventListener("input", () => { limit = batch; renderShelf(); });
  moreBtn?.addEventListener("click", () => { limit += batch; renderShelf(); });
  renderShelf();
}

// Series de lectura (/rutas/…): marcar libros como leídos y recordar la semana en curso.
for (const serie of document.querySelectorAll("[data-series]")) {
  const id = serie.dataset.series;
  const key = `biblioteca.serie.${id}.v1`;
  const steps = [...serie.querySelectorAll("[data-series-step]")];
  const weeks = [...serie.querySelectorAll("[data-series-week]")];
  const progress = serie.querySelector("[data-series-progress]");
  const next = serie.querySelector("[data-series-next]");
  let done = [];
  try { done = JSON.parse(localStorage.getItem(key) || "[]"); } catch {}
  const save = () => { try { localStorage.setItem(key, JSON.stringify(done)); } catch {} };
  const render = () => {
    for (const step of steps) {
      const read = done.includes(step.dataset.seriesStep);
      step.classList.toggle("is-read", read);
      const button = step.querySelector("[data-series-toggle]");
      if (button) {
        button.setAttribute("aria-pressed", String(read));
        button.textContent = read ? "Leído ✓" : "Marcar como leído";
      }
    }
    const current = weeks.findIndex((week) => [...week.querySelectorAll("[data-series-step]")].some((s) => !done.includes(s.dataset.seriesStep)));
    weeks.forEach((week, index) => {
      week.classList.toggle("is-current", index === current && done.length > 0);
      week.classList.toggle("is-done", current === -1 || index < current);
    });
    const count = steps.filter((s) => done.includes(s.dataset.seriesStep)).length;
    if (progress) progress.textContent = `${count} de ${steps.length} libros leídos`;
    if (next) {
      if (current === -1) { next.textContent = "Serie completada ✓"; next.href = "#preguntas"; }
      else { next.textContent = count ? `Seguir con la semana ${current + 1} ↓` : "Empezar la semana 1 ↓"; next.href = `#semana-${current + 1}`; }
    }
  };
  for (const step of steps) {
    step.querySelector("[data-series-toggle]")?.addEventListener("click", () => {
      const route = step.dataset.seriesStep;
      done = done.includes(route) ? done.filter((r) => r !== route) : [...done, route];
      save();
      track("series_book_toggle", { series: id, book: route, read: done.includes(route), total: done.length });
      render();
    });
  }
  render();
}

const menus = [...document.querySelectorAll(".nav-disclosure")];
for (const menu of menus) {
  menu.addEventListener("toggle", () => {
    if (menu.open) for (const other of menus) if (other !== menu) other.open = false;
  });
}
document.addEventListener("click", (event) => {
  if (!event.target.closest(".nav-disclosure")) for (const menu of menus) menu.open = false;
});
document.addEventListener("keydown", (event) => {
  if (event.key !== "Escape") return;
  const open = menus.find((menu) => menu.open);
  if (open) { open.open = false; open.querySelector("summary").focus(); }
});

// Compact mobile navigation with a no-JavaScript visible fallback.
const mobileMenu = document.querySelector('.mobile-menu-toggle');
const primaryNav = document.querySelector('#primary-navigation');
if (mobileMenu && primaryNav) {
  document.documentElement.classList.add('nav-ready');
  mobileMenu.hidden=false;
  const closeMenu=()=>{primaryNav.classList.remove('is-open');mobileMenu.setAttribute('aria-expanded','false');};
  mobileMenu.addEventListener('click',()=>{const open=primaryNav.classList.toggle('is-open');mobileMenu.setAttribute('aria-expanded',String(open));});
  primaryNav.addEventListener('keydown',event=>{if(event.key==='Escape'){closeMenu();mobileMenu.focus();}});
  primaryNav.addEventListener('click',event=>{if(event.target.closest('a'))closeMenu();});
  matchMedia('(min-width:761px)').addEventListener('change',closeMenu);
}

// Keep readable HTML without JavaScript; load motion only when requested by the device.
const animated = document.querySelector('.opening,.category-hero,.book-detail,.catalog,.folio-page-head,.folio-article-head');
if (animated && matchMedia('(prefers-reduced-motion: no-preference)').matches) {
  const library = document.createElement('script');
  library.src = '/gsap.min.js';
  library.addEventListener('load', () => {
    const gsap = window.gsap;
    const media = gsap.matchMedia();
    media.add('(prefers-reduced-motion: no-preference)', () => {
      const hero = document.querySelector('.opening-copy,.category-hero>div,.book-detail>div:last-child,.folio-page-head,.folio-article-head');
      if (hero) gsap.from([...hero.children], {y:24,duration:.65,stagger:.09,ease:'power3.out',clearProps:'transform'});
      const cover = document.querySelector('.featured-book>img,.book-detail .featured img');
      if (cover) gsap.from(cover,{y:32,rotation:0,duration:.85,delay:.12,ease:'power3.out',clearProps:'transform'});
      const observer = new IntersectionObserver(entries => {
        for (const entry of entries) {
          if (!entry.isIntersecting) continue;
          observer.unobserve(entry.target);
          const children=[...entry.target.children].filter(el=>!el.hidden);
          gsap.from(children,{y:20,duration:.55,stagger:.065,ease:'power2.out',clearProps:'transform'});
        }
      },{threshold:.08});
      document.querySelectorAll('.book-grid,.feature-grid,.product-grid,.library-paths,.history-grid>ol,.subsections,.timeline,.collection-grid,.route-steps').forEach(el=>observer.observe(el));
      const handlers=[];
      document.querySelectorAll('.nav-disclosure').forEach(menu=>{
        const handler=()=>{if(menu.open) gsap.fromTo(menu.querySelector('.nav-panel'),{y:-8,opacity:0},{y:0,opacity:1,duration:.2,ease:'power2.out',clearProps:'all'})};
        menu.addEventListener('toggle',handler); handlers.push([menu,handler]);
      });
      return ()=>{observer.disconnect();handlers.forEach(([el,fn])=>el.removeEventListener('toggle',fn));};
    });
  }, {once:true});
  document.head.append(library);
}

if (document.querySelector('.entry')) {
  const progress = document.createElement('div');
  progress.className = 'reading-progress';
  progress.setAttribute('aria-hidden','true');
  document.body.append(progress);
  let queued = false;
  const updateProgress = () => {
    const range = document.documentElement.scrollHeight - innerHeight;
    progress.style.transform = `scaleX(${range > 0 ? Math.min(1,scrollY/range) : 0})`;
    queued = false;
  };
  addEventListener('scroll', () => { if (!queued) {queued=true; requestAnimationFrame(updateProgress);} }, {passive:true});
  updateProgress();
}


// Store only known book paths. Never render persisted strings as HTML.
(() => {
  const key='biblioteca.saved-books.v1';
  const saveButton=document.querySelector('[data-save-route]');
  const library=document.querySelector('[data-personal-library]');
  if (!saveButton && !library) return;
  const read=()=>{
    const parsed=JSON.parse(localStorage.getItem(key)||'[]');
    if (!Array.isArray(parsed)) throw new Error('invalid saved list');
    return [...new Set(parsed.filter(value=>typeof value==='string' && /^\/[\w%\-/.]+\/$/.test(value)))];
  };
  const write=values=>{localStorage.setItem(key,JSON.stringify(values));window.dispatchEvent(new Event('biblioteca:local-change'));};
  // Progreso de lectura online (lo guarda lector-libro.js), indexado por la ruta de la ficha.
  const marksKey='biblioteca.lectura.v1';
  const readMarks=()=>{
    try{
      const data=JSON.parse(localStorage.getItem(marksKey)||'{}');const byRoute={};
      for(const [slug,mark] of Object.entries(data&&typeof data==='object'?data:{})){
        if(mark&&typeof mark.bookRoute==='string'&&/^\/leer\/[\w-]+\/([\w-]+\/)?$/.test(mark.route||''))byRoute[mark.bookRoute]={...mark,slug};
      }
      return byRoute;
    }catch{return {};}
  };
  const forgetMark=route=>{
    try{
      const data=JSON.parse(localStorage.getItem(marksKey)||'{}');
      for(const [slug,mark] of Object.entries(data))if(mark&&mark.bookRoute===route)delete data[slug];
      localStorage.setItem(marksKey,JSON.stringify(data));
    }catch{}
  };
  const pct=mark=>Math.max(0,Math.min(100,Math.round((Number(mark.progress)||0)*100)));
  const showProgress=(row,mark)=>{
    let box=row.querySelector('.saved-progress');
    if(!mark){box?.remove();row.classList.remove('is-reading');return;}
    if(!box){box=document.createElement('div');box.className='saved-progress';row.querySelector('a')?.after(box);}
    box.replaceChildren();
    const bar=document.createElement('div');bar.className='continue-bar';
    const fill=document.createElement('span');fill.style.width=pct(mark)+'%';bar.append(fill);
    const link=Object.assign(document.createElement('a'),{href:mark.route,textContent:`Seguir leyendo · ${pct(mark)} % ↗`});
    const detail=Object.assign(document.createElement('p'),{textContent:String(mark.chapterTitle||'')});
    box.append(bar,link,detail);row.classList.add('is-reading');
  };
  const readOnline=document.querySelector('[data-read-online]');
  if(readOnline&&saveButton){
    const mark=readMarks()[saveButton.dataset.saveRoute];
    if(mark){readOnline.href=mark.route;readOnline.textContent=`Seguir leyendo · ${pct(mark)} % ↗`;}
  }
  const message=document.querySelector('.save-message');
  const status=library?.querySelector('[data-library-status]');
  const rows=library ? [...library.querySelectorAll('[data-saved-route]')] : [];
  const announceError=()=>{
    const target=message||status;
    if(target) target.textContent='No se puede acceder a tu selección guardada. Comprueba que el almacenamiento del navegador esté permitido.';
  };
  const refresh=()=>{
    try {
      const saved=read();
      if(saveButton){const active=saved.includes(saveButton.dataset.saveRoute);saveButton.setAttribute('aria-pressed',String(active));saveButton.textContent=active?'Guardado · Quitar':'Guardar libro';}
      if(library){
        let count=0;const marks=readMarks();
        for(const row of rows){row.hidden=!saved.includes(row.dataset.savedRoute);if(!row.hidden)count++;showProgress(row,row.hidden?null:marks[row.dataset.savedRoute]);}
        // Lo que estás leyendo, primero y por orden de última lectura.
        const list=rows[0]?.parentElement;
        if(list)[...rows].sort((a,b)=>(marks[b.dataset.savedRoute]?.updated||0)-(marks[a.dataset.savedRoute]?.updated||0)).forEach(row=>list.append(row));status.textContent=count===1?'1 libro guardado':`${count} libros guardados`;library.querySelector('[data-library-empty]').hidden=count>0;}
    } catch {announceError();}
  };
  if(saveButton){
    saveButton.hidden=false;
    saveButton.addEventListener('click',()=>{
      try {
        const saved=read(), route=saveButton.dataset.saveRoute, exists=saved.includes(route);
        write(exists?saved.filter(value=>value!==route):[...saved,route]);
        track(exists ? 'book_unsaved' : 'book_saved', { route });
        refresh();message.textContent=exists?'Libro quitado de tu biblioteca.':'Libro guardado. Lo encontrarás en «Mi biblioteca».';
        if(window.gsap && matchMedia('(prefers-reduced-motion: no-preference)').matches) window.gsap.fromTo(saveButton,{scale:.96},{scale:1,duration:.25,ease:'power2.out',clearProps:'transform'});
      } catch {announceError();}
    });
  }
  if(library) library.addEventListener('click',event=>{
    const button=event.target.closest('[data-remove-route]');if(!button)return;
    try{
      const visibleButtons=rows.filter(row=>!row.hidden).map(row=>row.querySelector('[data-remove-route]'));
      const index=visibleButtons.indexOf(button);
      write(read().filter(value=>value!==button.dataset.removeRoute));forgetMark(button.dataset.removeRoute);refresh();
      const next=visibleButtons[index+1]||visibleButtons[index-1]||library.querySelector('.library-empty a');next?.focus();
    }catch{announceError();}
  });
  addEventListener('storage',event=>{if(event.key===key || event.key===marksKey || event.key===null)refresh();});
  addEventListener('biblioteca:synced',refresh);
  refresh();
})();

// The same catalog, presented as a visual shelf or a compact reading list.
for (const listing of document.querySelectorAll('.category-listing')) {
  if(!listing.querySelector('.book-grid')) continue;
  const toolbar=document.createElement('div'); toolbar.className='view-controls';
  const label=document.createElement('span');label.textContent='Explora a tu manera';toolbar.append(label);
  const group=document.createElement('div');group.setAttribute('role','group');group.setAttribute('aria-label','Presentación de libros');toolbar.append(group);
  const buttons=[];
  const select=(mode,animate=false)=>{
    listing.dataset.view=mode;
    for(const button of buttons)button.setAttribute('aria-pressed',String(button.dataset.mode===mode));
    try{sessionStorage.setItem('biblioteca.catalog-view',mode)}catch{}
    if(animate && window.gsap && matchMedia('(prefers-reduced-motion: no-preference)').matches){
      const first=listing.querySelector('.book-grid');
      window.gsap.fromTo(first,{opacity:.5,y:8},{opacity:1,y:0,duration:.3,ease:'power2.out',clearProps:'all'});
    }
  };
  for(const [mode,text] of [['grid','Portadas'],['list','Lista']]){
    const button=document.createElement('button');button.type='button';button.dataset.mode=mode;button.textContent=text;button.addEventListener('click',()=>select(mode,true));buttons.push(button);group.append(button);
  }
  listing.prepend(toolbar);
  let mode='grid';try{if(sessionStorage.getItem('biblioteca.catalog-view')==='list')mode='list'}catch{}
  select(mode);
}

// Reading appearance is local to the current page; content and URLs stay intact.
if(document.querySelector('.reader-v2')){
 const toolbar=document.querySelector('.reader-toolbar');toolbar.hidden=false;
 const activePaper=document.body.dataset.paper||'sepia';
 toolbar.querySelectorAll('[data-paper]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.paper===activePaper)));
 let readingSize=19;
 toolbar.addEventListener('click',async event=>{
  const button=event.target.closest('button');if(!button)return;
  if(button.dataset.paper){document.body.dataset.paper=button.dataset.paper;toolbar.querySelectorAll('[data-paper]').forEach(b=>b.setAttribute('aria-pressed',String(b===button)));}
  if(button.dataset.textSize){readingSize=Math.max(16,Math.min(28,readingSize+Number(button.dataset.textSize)));document.body.style.setProperty('--reading-size',readingSize+'px');toolbar.querySelectorAll('[data-text-size]').forEach(b=>b.disabled=(readingSize===16&&Number(b.dataset.textSize)<0)||(readingSize===28&&Number(b.dataset.textSize)>0));}
  if(button.hasAttribute('data-text-font')){const sans=button.getAttribute('aria-pressed')!=='true';button.setAttribute('aria-pressed',String(sans));document.body.style.setProperty('--reading-font',sans?'Inter, sans-serif':'Georgia, serif');}
  if(button.hasAttribute('data-share-page')){try{await navigator.clipboard.writeText(location.origin+location.pathname);toolbar.querySelector('[data-reader-status]').textContent='Enlace copiado.';}catch{toolbar.querySelector('[data-reader-status]').textContent='Puedes copiar el enlace desde la barra de direcciones.';}}
 });
}


// Seguir leyendo: muestra en la portada y en Mi biblioteca el punto donde se dejó cada lectura online.
// Los datos los guarda lector-libro.js en este navegador. Nunca se insertan como HTML.
(() => {
  // En «Mi biblioteca» el progreso va dentro de cada libro guardado; aquí solo la portada.
  const home = location.pathname === '/' ? document.querySelector('main > section') : null
  if (!home) return
  let marks = []
  try {
    const data = JSON.parse(localStorage.getItem('biblioteca.lectura.v1') || '{}')
    marks = Object.values(data && typeof data === 'object' ? data : {})
      .filter(m => m && /^\/leer\/[\w-]+\/([\w-]+\/)?$/.test(m.route || '') && typeof m.bookTitle === 'string')
      .sort((a, b) => (b.updated || 0) - (a.updated || 0)).slice(0, 3)
  } catch { return }
  if (!marks.length) return
  const section = document.createElement('section')
  section.className = 'dashboard-route continue-reading-home'
  const text = document.createElement('div')
  const eyebrow = Object.assign(document.createElement('p'), { className: 'eyebrow', textContent: 'Seguir leyendo' })
  const title = Object.assign(document.createElement('h2'), { textContent: marks[0].bookTitle })
  const pct = Math.max(0, Math.min(100, Math.round((Number(marks[0].progress) || 0) * 100)))
  const detail = Object.assign(document.createElement('p'), { textContent: `${marks[0].chapterTitle || ''} · ${pct} % leído` })
  text.append(eyebrow, title, detail)
  for (const other of marks.slice(1)) {
    const link = Object.assign(document.createElement('a'), { href: other.route, textContent: `También: ${other.bookTitle} ↗` })
    const line = document.createElement('p'); line.append(link); text.append(line)
  }
  const button = Object.assign(document.createElement('a'), { className: 'button', href: marks[0].route, textContent: 'Continuar donde lo dejaste ↗' })
  section.append(text, button)
  home.after(section)
})()

// Afiliados de Amazon por país: el lector va a la tienda donde puede comprar.
// Rellena la etiqueta de cada tienda; mientras esté vacía, los enlaces se quedan en amazon.es.
;(() => {
  const STORES = {
    mx: { host: 'www.amazon.com.mx', tag: '' },  // México (programa cerrado a nuevos afiliados: sin etiqueta va a amazon.com)
    us: { host: 'www.amazon.com', tag: 'labibliote0e6-20' },  // EE. UU. y resto de América
  };
  const AMERICA = ['US', 'AR', 'BO', 'CL', 'CO', 'CR', 'CU', 'DO', 'EC', 'SV', 'GT', 'HN', 'NI', 'PA', 'PY', 'PE', 'PR', 'UY', 'VE'];
  const links = document.querySelectorAll('a[data-query][href*="amazon.es"]');
  if (!links.length || !Object.values(STORES).some((store) => store.tag)) return;
  const apply = (country) => {
    const store = country === 'MX' && STORES.mx.tag ? STORES.mx : (country === 'MX' || AMERICA.includes(country)) ? STORES.us : null;
    if (!store || !store.tag) return;
    links.forEach((link) => {
      link.href = `https://${store.host}/s?k=${link.dataset.query}&i=stripbooks&tag=${store.tag}`;
    });
  };
  let cached = null;
  try { cached = sessionStorage.getItem('biblioteca.pais'); } catch (error) {}
  if (cached !== null) return apply(cached);
  fetch('/api/pais').then((response) => response.json()).then(({ country }) => {
    try { sessionStorage.setItem('biblioteca.pais', country || ''); } catch (error) {}
    apply(country || '');
  }).catch(() => {});
})();

// Aviso amable y editorial cuando un bloqueador impide cargar AdSense.
;(() => {
  const DISMISS_KEY = 'biblioteca.adblock.dismissed';
  const DAYS_7 = 7 * 24 * 60 * 60 * 1000;
  const forceTest = new URLSearchParams(location.search).get('test-adblock') === '1';
  if (!forceTest) {
    if (navigator.onLine === false) return;
    if (!document.querySelector('script[src*="adsbygoogle.js"]')) return;
    try {
      const until = Number(localStorage.getItem(DISMISS_KEY) || 0);
      if (until > Date.now()) return;
    } catch {}
  }

  const showNotice = () => {
    if (document.querySelector('.reader-support-backdrop')) return;
    const backdrop = document.createElement('div');
    backdrop.className = 'reader-support-backdrop';
    const notice = document.createElement('aside');
    notice.className = 'reader-support-notice';
    notice.setAttribute('role', 'dialog');
    notice.setAttribute('aria-modal', 'true');
    notice.setAttribute('aria-label', 'Apoyo a la biblioteca');

    const close = Object.assign(document.createElement('button'), {
      type: 'button',
      className: 'reader-support-close',
      textContent: '×',
    });
    close.setAttribute('aria-label', 'Cerrar aviso');

    const kicker = Object.assign(document.createElement('p'), {
      className: 'reader-support-kicker',
      textContent: 'Lectura abierta y gratuita',
    });
    const title = Object.assign(document.createElement('h2'), {
      className: 'reader-support-title',
      textContent: '¿Usas bloqueador de anuncios?',
    });
    const body = Object.assign(document.createElement('p'), {
      className: 'reader-support-text',
      textContent: 'Esta biblioteca se sostiene gracias al pago con los anuncios, lo que nos permite mantener todos los libros, resúmenes y guías gratis y sin registros.',
    });

    const actions = document.createElement('div');
    actions.className = 'reader-support-actions';
    const reloadBtn = Object.assign(document.createElement('button'), {
      type: 'button',
      className: 'reader-support-primary',
      textContent: 'Ya lo desactivé · Recargar',
    });
    const continueBtn = Object.assign(document.createElement('button'), {
      type: 'button',
      className: 'reader-support-secondary',
      textContent: 'Seguir leyendo',
    });
    actions.append(reloadBtn, continueBtn);

    const paperBox = document.querySelector('[data-paper-box]');
    const alt = document.createElement('p');
    alt.className = 'reader-support-alt';
    const altLink = Object.assign(document.createElement('a'), {
      href: paperBox ? '#edicion-papel' : '/libros-pdf-gratis/',
      textContent: paperBox ? 'O apoya consiguiendo la edición en papel ↗' : 'Explorar ediciones recomendadas ↗',
    });
    if (paperBox) {
      altLink.addEventListener('click', (event) => {
        event.preventDefault();
        dismiss();
        paperBox.scrollIntoView({ behavior: 'smooth', block: 'center' });
      });
    }
    alt.append(altLink);

    const onKey = (event) => {
      if (event.key === 'Escape') dismiss();
    };
    const dismiss = () => {
      try { localStorage.setItem(DISMISS_KEY, String(Date.now() + DAYS_7)); } catch {}
      document.removeEventListener('keydown', onKey);
      backdrop.remove();
    };
    close.addEventListener('click', dismiss);
    continueBtn.addEventListener('click', dismiss);
    backdrop.addEventListener('click', (event) => { if (event.target === backdrop) dismiss(); });
    document.addEventListener('keydown', onKey);
    reloadBtn.addEventListener('click', () => location.reload());

    notice.append(close, kicker, title, body, actions, alt);
    backdrop.append(notice);
    document.body.append(backdrop);
    close.focus({ preventScroll: true });
  };

  const detect = async () => {
    if (forceTest) return showNotice();
    let cosmeticBlocked = false;
    try {
      const bait = document.createElement('div');
      bait.className = 'adsbox ad-banner pub_300x250';
      bait.setAttribute('aria-hidden', 'true');
      bait.style.cssText = 'position:fixed;left:-9999px;top:-9999px;width:1px;height:1px;pointer-events:none';
      bait.textContent = '\u00a0';
      document.body.append(bait);
      const cs = getComputedStyle(bait);
      cosmeticBlocked = cs.display === 'none' || cs.visibility === 'hidden' || bait.offsetHeight === 0;
      bait.remove();
    } catch {}
    if (cosmeticBlocked) return showNotice();

    let networkBlocked = false;
    try {
      await fetch('https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-6008420349068161', {
        method: 'HEAD',
        mode: 'no-cors',
        cache: 'no-store',
      });
    } catch {
      networkBlocked = !(window.adsbygoogle && window.adsbygoogle.loaded);
    }
    if (networkBlocked) showNotice();
  };

  const run = () => setTimeout(detect, forceTest ? 150 : 1800);
  if (document.readyState === 'complete') run();
  else window.addEventListener('load', run, { once: true });
})();

// Bloque «Citar o enlazar esta guía» en rutas y guías de lectura para facilitar backlinks.
;(() => {
  const host = document.querySelector('.route-page .entry, .guide .entry');
  if (!host || host.querySelector('.cite-box')) return;
  const h1 = document.querySelector('h1');
  const titleText = (h1 ? h1.textContent : document.title).replace(/\s+/g, ' ').trim();
  const canonical = document.querySelector('link[rel="canonical"]');
  const url = canonical ? canonical.href : (location.origin + location.pathname);
  const citation = `La Biblioteca Filosófica. «${titleText}». ${url}`;
  const htmlSnippet = `<a href="${url}">${titleText.replace(/[<>&"]/g, c => ({ '<': '&lt;', '>': '&gt;', '&': '&amp;', '"': '&quot;' }[c]))} — La Biblioteca Filosófica</a>`;

  const box = document.createElement('aside');
  box.className = 'cite-box';
  box.setAttribute('aria-label', 'Citar o enlazar este recurso');
  const kicker = Object.assign(document.createElement('p'), { className: 'cite-box-kicker', textContent: 'Para docentes, blogs y trabajos' });
  const heading = Object.assign(document.createElement('h2'), { className: 'cite-box-title', textContent: 'Citar o enlazar esta guía' });
  const preview = Object.assign(document.createElement('p'), { className: 'cite-box-sample', textContent: citation });
  const actions = document.createElement('div');
  actions.className = 'cite-box-actions';
  const btnCite = Object.assign(document.createElement('button'), { type: 'button', textContent: 'Copiar cita bibliográfica' });
  const btnHtml = Object.assign(document.createElement('button'), { type: 'button', textContent: 'Copiar enlace HTML' });
  const status = Object.assign(document.createElement('span'), { className: 'cite-box-status' });
  status.setAttribute('role', 'status');

  const copyText = async (value, label) => {
    try {
      await navigator.clipboard.writeText(value);
      status.textContent = label;
    } catch {
      status.textContent = 'Selecciona y copia la referencia superior.';
    }
  };
  btnCite.addEventListener('click', () => copyText(citation, 'Cita bibliográfica copiada.'));
  btnHtml.addEventListener('click', () => copyText(htmlSnippet, 'Enlace HTML copiado.'));

  actions.append(btnCite, btnHtml, status);
  box.append(kicker, heading, preview, actions);
  const rights = host.querySelector('.rights-note');
  if (rights) rights.before(box);
  else host.append(box);
})();

// Carga diferida de sincronización en cualquier página solo si el lector ya inició sesión.
(() => {
  try {
    if (location.pathname === '/mi-biblioteca/' || localStorage.getItem('biblioteca.auth.active') !== '1') return;
  } catch { return; }
  const loadScript = (src) => new Promise((resolve, reject) => {
    const s = document.createElement('script'); s.src = src; s.defer = true;
    s.onload = resolve; s.onerror = reject; document.head.append(s);
  });
  loadScript('/supabase-config.js?v=a499adcf').then(() => loadScript('/sync-biblioteca.js?v=e531a07a')).catch(() => {});
})();

// Muestra en la cabecera cuántos libros tiene el lector en «Mi biblioteca».
(() => {
  const link = document.querySelector('.header-tools .personal-link');
  if (!link) return;
  const updateCount = () => {
    try {
      const saved = JSON.parse(localStorage.getItem('biblioteca.saved-books.v1') || '[]');
      const n = Array.isArray(saved) ? new Set(saved).size : 0;
      link.textContent = n > 0 ? `Mi biblioteca · ${n}` : 'Mi biblioteca';
    } catch {}
  };
  addEventListener('storage', updateCount);
  addEventListener('biblioteca:local-change', updateCount);
  addEventListener('biblioteca:synced', updateCount);
  updateCount();
})();

// Boletín por correo (Brevo, doble confirmación). Recuadro en un punto visible de cada tipo de página (no al pie):
// portada tras el buscador, capítulos tras la paginación, guías y artículos tras el resumen rápido, fichas tras el
// aviso de la guía. Ni en el propio boletín ni en privacidad. El formulario de /boletin/ usa el mismo envío.
// Ver api/suscribir.js y boletin.py.
;(() => {
  const KEY = 'biblioteca.boletin.v1';
  const path = location.pathname;
  const skip = /^\/(boletin|politica-de-privacidad)\//.test(path);
  const footer = document.querySelector('footer.editorial-footer');
  let done = false;
  try { done = localStorage.getItem(KEY) === 'enviado'; } catch {}
  if (footer && !skip && !done) {
    const box = document.createElement('section');
    box.className = 'boletin-box';
    box.setAttribute('aria-labelledby', 'boletin-titulo');
    box.innerHTML = `<div class="boletin-texto"><p class="eyebrow">Boletín gratuito</p>
<h2 id="boletin-titulo">Una lectura clásica cada semana en tu correo</h2>
<p>Una obra para leer gratis, su resumen y una idea para pensar. Sin publicidad y con baja en un clic.</p></div>
<form class="boletin-form" data-boletin data-origen="recuadro" novalidate>
<label for="boletin-email">Tu correo electrónico</label>
<div class="boletin-fila"><input id="boletin-email" type="email" name="email" autocomplete="email" required placeholder="nombre@correo.com"><button type="submit">Suscribirme</button></div>
<input class="boletin-trampa" type="text" name="web" tabindex="-1" autocomplete="off" aria-hidden="true">
<label class="boletin-acepto"><input type="checkbox" name="acepto" required> Acepto recibir el boletín y la <a href="/politica-de-privacidad/">política de privacidad</a>.</label>
<p class="boletin-estado" role="status"></p></form>`;
    const q = (selector) => document.querySelector(selector);
    const spot = (path === '/' && q('.folio-discover') && ['after', q('.folio-discover')])
      || (q('.reader-article .chapter-pager') && ['after', q('.reader-article .chapter-pager')])
      || (q('.reader-article .quick-answer') && ['after', q('.reader-article .quick-answer')])
      || (q('.reader-article .guide-callout') && ['after', q('.reader-article .guide-callout')])
      || (q('.reader-article .entry > h2:nth-of-type(3)') && ['before', q('.reader-article .entry > h2:nth-of-type(3)')])
      || ['before', footer];
    if (spot[1].closest('.reader-article')) box.classList.add('boletin-box--en-texto');
    spot[1][spot[0]](box);
  }
  document.querySelectorAll('form[data-boletin]').forEach((form) => {
    const status = form.querySelector('.boletin-estado');
    const button = form.querySelector('button[type=submit]');
    const say = (text, ok) => { status.textContent = text; status.dataset.ok = ok ? '1' : '0'; };
    form.addEventListener('submit', async (event) => {
      event.preventDefault();
      const email = form.elements.email.value.trim();
      if (!form.elements.email.checkValidity() || !email) return say('Escribe un correo electrónico válido.', false);
      if (!form.elements.acepto.checked) return say('Marca la casilla para aceptar la política de privacidad.', false);
      button.disabled = true; say('Enviando…', true);
      try {
        const res = await fetch('/api/suscribir/', {
          method: 'POST', headers: { 'content-type': 'application/json' },
          body: JSON.stringify({ email, acepto: true, web: form.elements.web.value, origen: `${form.dataset.origen} ${path}` }),
        });
        const data = await res.json().catch(() => ({}));
        if (!res.ok || !data.ok) throw new Error(data.error || res.status);
        say('¡Casi está! Te hemos enviado un correo: pulsa el enlace para confirmar la suscripción.', true);
        form.querySelectorAll('.boletin-fila, label').forEach((el) => { el.hidden = true; });
        try { localStorage.setItem(KEY, 'enviado'); } catch {}
        track('newsletter_signup', { placement: form.dataset.origen, page_path: path });
      } catch (error) {
        say(String(error.message) === 'email' ? 'Ese correo no parece válido. Revísalo, por favor.'
          : 'No hemos podido completar la suscripción. Inténtalo de nuevo en unos minutos.', false);
      } finally { button.disabled = false; }
    });
  });
})();

// Cuenta: botón «Entrar» siempre visible en la cabecera, ventana de acceso con Google y One Tap.
// La sesión la lleva sync-biblioteca.js (Supabase); aquí solo se carga cuando hace falta, para no pesar en cada página.
;(() => {
  const AUTH_HINT = 'biblioteca.auth.active';
  const VISITS = 'biblioteca.visitas.v1';
  const get = (key) => { try { return localStorage.getItem(key); } catch { return null; } };
  const set = (key, value) => { try { localStorage.setItem(key, value); } catch {} };
  const loggedIn = () => get(AUTH_HINT) === '1';
  const path = location.pathname;
  const GOOGLE_G = '<svg class="g-logo" viewBox="0 0 48 48" aria-hidden="true"><path fill="#EA4335" d="M24 9.5c3.5 0 6.6 1.2 9.1 3.6l6.8-6.8C35.8 2.4 30.3 0 24 0 14.6 0 6.6 5.4 2.6 13.3l7.9 6.1C12.4 13.6 17.7 9.5 24 9.5z"/><path fill="#4285F4" d="M46.1 24.6c0-1.6-.1-3.1-.4-4.6H24v9h12.4c-.5 2.9-2.2 5.3-4.6 6.9l7.4 5.7c4.3-4 6.9-9.9 6.9-17z"/><path fill="#FBBC05" d="M10.5 28.6c-.5-1.4-.8-3-.8-4.6s.3-3.2.8-4.6l-7.9-6.1C.9 16.6 0 20.2 0 24s.9 7.4 2.6 10.7l7.9-6.1z"/><path fill="#34A853" d="M24 48c6.5 0 11.9-2.1 15.9-5.8l-7.4-5.7c-2.1 1.4-4.8 2.3-8.5 2.3-6.3 0-11.6-4.1-13.5-9.8l-7.9 6.1C6.6 42.6 14.6 48 24 48z"/></svg>';
  const USER_ICON = '<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.8"><circle cx="12" cy="8" r="4"/><path d="M4 21c1.5-4 4.5-6 8-6s6.5 2 8 6"/></svg>';

  const loadScript = (src) => new Promise((resolve, reject) => {
    if (document.querySelector(`script[src="${src}"]`)) return resolve();
    const script = Object.assign(document.createElement('script'), { src, async: true });
    script.onload = resolve; script.onerror = reject;
    document.head.append(script);
  });
  const waitAuth = () => new Promise((resolve) => {
    const started = Date.now();
    const check = () => window.bibliotecaAuth ? resolve(window.bibliotecaAuth)
      : Date.now() - started > 15000 ? resolve(null) : setTimeout(check, 150);
    check();
  });
  let loading = null;
  const loadAuth = () => (loading ||= loadScript('/supabase-config.js?v=a499adcf').then(() => loadScript('/sync-biblioteca.js?v=e531a07a')).then(waitAuth).catch(() => null));
  window.bibliotecaLoadAuth = loadAuth;

  const savedCount = () => {
    try { const s = JSON.parse(get('biblioteca.saved-books.v1') || '[]'); return Array.isArray(s) ? new Set(s).size : 0; } catch { return 0; }
  };

  // Botón de la cabecera (sustituye al enlace «Mi biblioteca», que el CSS ocultaba en móvil y portátiles).
  const tools = document.querySelector('.masthead .header-tools');
  let pill = null;
  const renderPill = () => {
    if (!tools) return;
    const fresh = loggedIn()
      ? Object.assign(document.createElement('a'), { href: '/mi-biblioteca/', className: 'account-pill is-in' })
      : Object.assign(document.createElement('button'), { type: 'button', className: 'account-pill' });
    const n = savedCount();
    fresh.innerHTML = USER_ICON + (loggedIn() ? `<span>Mi biblioteca${n ? ` · ${n}` : ''}</span>` : '<span>Entrar</span>');
    if (!loggedIn()) fresh.dataset.accountOpen = 'cabecera';
    if (pill) pill.replaceWith(fresh); else tools.prepend(fresh);
    pill = fresh;
  };
  renderPill();

  // Portada: si ya hay sesión, la tarjeta de acceso pasa a llevar a la biblioteca personal.
  const heroButton = document.querySelector('.hero-desk-card [data-account-open]');
  if (heroButton && loggedIn()) {
    const card = heroButton.closest('.hero-desk-card');
    card.querySelector('h2').textContent = 'Tu biblioteca te espera';
    card.querySelector('.hero-desk-copy p').textContent = 'Sigue leyendo donde lo dejaste: tus libros, tu marcapáginas y tus sellos están sincronizados.';
    const a = Object.assign(document.createElement('a'), { href: '/mi-biblioteca/', className: 'hero-desk-primary', textContent: 'Abrir mi biblioteca ↗' });
    heroButton.replaceWith(a);
  }

  // Ventana de acceso.
  let dialog = null;
  const buildDialog = () => {
    dialog = document.createElement('dialog');
    dialog.className = 'account-dialog';
    dialog.setAttribute('aria-labelledby', 'account-title');
    dialog.innerHTML = `<button class="account-close" type="button" aria-label="Cerrar">×</button>
<p class="eyebrow">Cuenta gratuita · sin contraseña</p>
<h2 id="account-title">Tu biblioteca, contigo en todos tus dispositivos</h2>
<ul class="account-benefits">
<li><strong>Sigue leyendo donde lo dejaste</strong>, en el móvil o en el ordenador.</li>
<li><strong>Guarda libros en tus baldas</strong> y marca lo que lees y lo que quieres leer.</li>
<li><strong>Consigue sellos y retratos de filósofos</strong> a medida que avanzas.</li>
</ul>
<div class="account-google" data-account-google><span class="account-loading">${GOOGLE_G} Preparando el acceso con Google…</span></div>
<p class="account-alt"><a href="/mi-biblioteca/" data-account-email>Prefiero entrar con mi correo</a></p>
<p class="account-status" role="status" aria-live="polite"></p>
<p class="account-legal">Solo usamos tu correo para guardar tu biblioteca. <a href="/politica-de-privacidad/">Privacidad</a></p>
<div class="account-boletin"><span>¿Prefieres una lectura por semana en tu correo?</span><a href="/boletin/">Suscribirme al boletín →</a></div>`;
    document.body.append(dialog);
    const close = () => dialog.close();
    dialog.querySelector('.account-close').addEventListener('click', () => { close(); track('login_prompt_dismiss', { location: dialog.dataset.source }); });
    dialog.addEventListener('click', (event) => { if (event.target === dialog) close(); });
    dialog.querySelector('[data-account-email]').addEventListener('click', () => track('login_prompt_more', { location: dialog.dataset.source }));
    const status = dialog.querySelector('.account-status');
    window.addEventListener('biblioteca:auth-status', (event) => {
      if (!dialog.open) return;
      status.textContent = event.detail.text;
      if (event.detail.user && /sincronizada/.test(event.detail.text)) {
        status.textContent = '¡Listo! Tu biblioteca ya está guardada en tu cuenta.';
        setTimeout(() => { close(); renderPill(); }, 1600);
      }
    });
    loadAuth().then((auth) => auth ? auth.renderGoogle(dialog.querySelector('[data-account-google]'), 'ventana') : false)
      .then((ok) => {
        dialog.querySelector('.account-loading')?.remove();
        if (!ok) dialog.querySelector('[data-account-google]').innerHTML = '<a class="account-fallback" href="/mi-biblioteca/">Entrar en Mi biblioteca ↗</a>';
      })
      .catch(() => { dialog.querySelector('[data-account-google]').innerHTML = '<a class="account-fallback" href="/mi-biblioteca/">Entrar en Mi biblioteca ↗</a>'; });
  };
  const openDialog = (source) => {
    if (loggedIn()) { location.href = '/mi-biblioteca/'; return; }
    if (!dialog) buildDialog();
    dialog.dataset.source = source;
    if (typeof dialog.showModal === 'function') dialog.showModal(); else dialog.setAttribute('open', '');
    track('login_prompt_view', { location: source });
  };
  window.bibliotecaOpenAccount = openDialog;
  document.addEventListener('click', (event) => {
    const trigger = event.target.closest?.('[data-account-open]');
    if (!trigger) return;
    event.preventDefault();
    openDialog(trigger.dataset.accountOpen || 'enlace');
  });
  // Sesión iniciada en otra pestaña o con One Tap: actualiza el botón.
  addEventListener('storage', (event) => { if (event.key === AUTH_HINT) renderPill(); });
  addEventListener('biblioteca:synced', renderPill);
  addEventListener('biblioteca:auth-status', (event) => { if (event.detail.user) setTimeout(renderPill, 300); });

  // One Tap desde la tercera página vista, fuera de los capítulos (allí está el aviso del marcapáginas).
  const visits = Number(get(VISITS) || 0) + 1;
  set(VISITS, String(visits));
  if (!loggedIn() && visits >= 3 && !/^\/(leer\/[^/]+\/(?!resumen\/)[^/]+|mi-biblioteca)\//.test(path)) {
    const go = () => loadAuth().then((auth) => auth?.oneTap('one_tap')).catch(() => {});
    setTimeout(() => ('requestIdleCallback' in window ? requestIdleCallback(go, { timeout: 4000 }) : go()), 6000);
  }
})();

// Bloques manuales de AdSense colocados según el tipo de página. Los anuncios automáticos
// in-page están apagados en AdSense; siguen el ancla y la viñeta. Cada bloque se pide cuando
// el lector se acerca (más visibilidad, mejor puja). En los capítulos nunca entre párrafos.
;(() => {
  if (!document.querySelector('script[src*="adsbygoogle.js"]')) return;
  const path = location.pathname;
  if (path === '/' || /^\/(mi-biblioteca|boletin|politica-de-privacidad)\//.test(path)) return;
  const article = document.querySelector('.reader-article, main article.reading');
  if (!article) return;
  const CLIENT = 'ca-pub-6008420349068161';
  const SLOT_MEDIO = '1887934644';   // contenido-medio (display adaptable)
  const SLOT_CAPITULO = '6569903387'; // lector-bottom, al acabar el capítulo
  const MIN_GAP = 1100;  // px mínimos entre anuncios
  const START = 700;     // nada en la primera pantalla del artículo

  // El <ins> se crea al acercarse el lector: push({}) rellena el primer <ins> pendiente de la
  // página, así que solo debe haber uno sin procesar cuando se llama.
  const fill = (aside) => {
    if (aside.dataset.pedido) return;
    aside.dataset.pedido = '1';
    const ins = document.createElement('ins');
    ins.className = 'adsbygoogle';
    ins.style.display = 'block';
    Object.assign(ins.dataset, { adClient: CLIENT, adSlot: aside.dataset.slot, adFormat: 'auto', fullWidthResponsive: 'true' });
    aside.append(ins);
    try { (window.adsbygoogle = window.adsbygoogle || []).push({}); } catch {}
  };
  const observer = 'IntersectionObserver' in window
    ? new IntersectionObserver((entries) => entries.forEach((e) => {
        if (!e.isIntersecting) return;
        observer.unobserve(e.target);
        fill(e.target);
      }), { rootMargin: '800px 0px' })
    : null;

  const make = (slot, kind) => {
    const aside = document.createElement('aside');
    aside.className = `ad-slot ad-slot--${kind}`;
    aside.setAttribute('aria-label', 'Publicidad');
    aside.dataset.slot = slot;
    aside.innerHTML = '<p class="ad-slot-label">Publicidad</p>';
    return aside;
  };
  const arm = (aside) => (observer ? observer.observe(aside) : fill(aside));

  const place = () => {
    const pager = article.querySelector('.chapter-pager');
    if (pager) {
      // Capítulo: un bloque justo al acabar el texto (bajo los controles del libro), antes de la
      // paginación y del boletín; nunca entre párrafos. Sin libro, tras la paginación.
      let anchor = article.querySelector('.book-mode-toggle');
      if (!anchor) {
        anchor = pager;
        if (anchor.nextElementSibling?.classList.contains('boletin-box')) anchor = anchor.nextElementSibling;
      }
      const aside = make(SLOT_CAPITULO, 'capitulo');
      anchor.after(aside);
      arm(aside);
      return;
    }
    // Guías, fichas y artículos: antes de algunos h2, espaciados, sin pisar otros anuncios ni el boletín.
    const top = (el) => el.getBoundingClientRect().top + scrollY;
    const base = top(article);
    // Uno cada ~2.500 px de artículo, hasta 8, repartidos a lo largo de la página
    // (≈11 % de la altura: muy por debajo del 30 % que tolera la Coalition for Better Ads).
    const height = article.offsetHeight;
    const max = Math.min(8, Math.floor(height / 2500));
    const gap = Math.max(MIN_GAP, (height / (max + 1)) * 0.75);
    const heads = [...article.querySelectorAll('h2, h3')].filter((h) =>
      !h.closest('aside, details, nav, .boletin-box, .chapter-pager, .quick-answer, .guide-callout, .paper-box'));
    let placed = 0;
    for (const h of heads) {
      if (placed >= max) break;
      const y = top(h);
      if (y - base < START) continue;
      const taken = [...document.querySelectorAll('.ad-slot, .boletin-box')].map(top);
      if (taken.some((t) => Math.abs(t - y) < gap)) continue;
      if (base + article.offsetHeight - y < 500) continue; // no al final del todo
      if (h.previousElementSibling?.matches('h2, h3, .ad-slot')) continue; // no entre título y subtítulo
      const aside = make(SLOT_MEDIO, 'medio');
      h.before(aside);
      placed += 1;
      arm(aside);
    }
  };
  const run = () => ('requestIdleCallback' in window ? requestIdleCallback(place, { timeout: 2500 }) : setTimeout(place, 300));
  if (document.readyState === 'complete') run(); else addEventListener('load', run, { once: true });
})();
