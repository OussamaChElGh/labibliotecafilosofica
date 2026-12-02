// «Mi biblioteca» como estantería: tres baldas (Leyendo, Quiero leer, Leídos) con los libros de lomo.
// Todo se guarda en este navegador (localStorage), sin cuenta:
//   biblioteca.saved-books.v1  rutas de las fichas guardadas (botón «Guardar libro» y lector online)
//   biblioteca.lectura.v1      marcapáginas del lector: capítulo y progreso de cada obra
//   biblioteca.estados.v1      estado elegido a mano para cada ficha: leyendo, quiero, leido
// Los textos guardados nunca se insertan como HTML.
(() => {
  const mount = document.querySelector('[data-bookcase]')
  if (!mount) return
  const SAVED = 'biblioteca.saved-books.v1'
  const MARKS = 'biblioteca.lectura.v1'
  const STATES = 'biblioteca.estados.v1'
  const AVATAR = 'biblioteca.avatar.v1'
  const ROUTE_INTRO = 'biblioteca.route.intro-filosofia.v1'
  const ROUTE = /^\/[\w%\-/.]+\/$/
  const SHELVES = [
    ['leyendo', 'Leyendo', 'Los libros que tienes entre manos.'],
    ['quiero', 'Quiero leer', 'Tu próxima lectura está aquí.'],
    ['leido', 'Leídos', 'Los que ya terminaste.'],
  ]
  const PALETTE = ['#143a2c', '#4a1820', '#16233b', '#4f3615', '#161015', '#2f3a2a', '#5a2a1c', '#263247']
  const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches

  const load = (key, fallback) => {
    try { const value = JSON.parse(localStorage.getItem(key) || 'null'); return value ?? fallback } catch { return fallback }
  }
  const store = (key, value) => { try { localStorage.setItem(key, JSON.stringify(value)); window.dispatchEvent(new Event('biblioteca:local-change')); return true } catch { return false } }
  const savedList = () => { const v = load(SAVED, []); return Array.isArray(v) ? [...new Set(v.filter(r => typeof r === 'string' && ROUTE.test(r)))] : [] }
  const marks = () => { const v = load(MARKS, {}); return v && typeof v === 'object' && !Array.isArray(v) ? v : {} }
  const states = () => { const v = load(STATES, {}); return v && typeof v === 'object' && !Array.isArray(v) ? v : {} }
  const hash = text => [...text].reduce((h, c) => (h * 31 + c.charCodeAt(0)) >>> 0, 7)
  const percent = value => Math.max(0, Math.min(100, Math.round((Number(value) || 0) * 100)))
  const el = (tag, className, text) => { const node = document.createElement(tag); if (className) node.className = className; if (text != null) node.textContent = text; return node }
  const track = (name, params) => { try { window.gtag && window.gtag('event', name, params) } catch {} }

  let catalog = []
  const byRoute = new Map()

  // Une ficha guardada, marcapáginas y estado en una sola entrada por libro.
  const entries = () => {
    const saved = savedList(), all = marks(), chosen = states()
    const markByRoute = {}
    for (const [slug, mark] of Object.entries(all)) {
      if (mark && typeof mark === 'object' && ROUTE.test(mark.bookRoute || '')) markByRoute[mark.bookRoute] = { ...mark, slug }
    }
    const routes = [...new Set([...saved, ...Object.keys(markByRoute)])]
    return routes.map(route => {
      const book = byRoute.get(route)
      const mark = markByRoute[route]
      if (!book && !mark) return null
      const progress = mark ? Number(mark.progress) || 0 : 0
      let state = ['leyendo', 'quiero', 'leido'].includes(chosen[route]) ? chosen[route] : null
      if (!state) state = progress >= 0.98 ? 'leido' : (mark ? 'leyendo' : 'quiero')
      return {
        route, state, progress, mark,
        title: book?.title || mark?.bookTitle || 'Libro',
        author: book?.author || '',
        cover: book?.cover || '',
        read: book?.read || '',
        chapters: book?.chapters || 0,
        color: book?.color || PALETTE[hash(route) % PALETTE.length],
        updated: mark?.updated || 0,
      }
    }).filter(Boolean)
  }

  // Lomo de un libro: ancho según su extensión, alto variable para que la balda no parezca un código de barras.
  const spine = entry => {
    const h = hash(entry.route)
    const button = el('button', 'spine')
    button.type = 'button'
    button.dataset.route = entry.route
    button.draggable = true
    const width = entry.chapters ? Math.min(62, 34 + Math.round(Math.sqrt(entry.chapters) * 3)) : 36 + (h % 14)
    button.style.setProperty('--spine-w', width + 'px')
    button.style.setProperty('--spine-h', (196 + (h % 5) * 11) + 'px')
    button.style.setProperty('--spine-color', entry.color)
    button.style.setProperty('--spine-tilt', (entry.state === 'leido' && h % 4 === 0) ? '-3deg' : '0deg')
    button.setAttribute('aria-label', `${entry.title}${entry.author ? ', de ' + entry.author : ''}. ${labelOf(entry)}`)
    const band = el('span', 'spine-band'); band.setAttribute('aria-hidden', 'true')
    const title = el('span', 'spine-title', entry.title)
    const author = el('span', 'spine-author', entry.author.split(' ').slice(-1)[0] || '')
    button.append(band, title, author)
    if (entry.state === 'leyendo' && entry.progress > 0) {
      const ribbon = el('span', 'spine-ribbon'); ribbon.style.setProperty('--ribbon', Math.max(12, percent(entry.progress)) + '%')
      ribbon.setAttribute('aria-hidden', 'true'); button.append(ribbon)
    }
    if (entry.state === 'leido') { const star = el('span', 'spine-star', '✦'); star.setAttribute('aria-hidden', 'true'); button.append(star) }
    return button
  }
  const labelOf = entry => entry.state === 'leyendo' ? `Leyendo, ${percent(entry.progress)} % leído`
    : entry.state === 'leido' ? 'Leído' : 'Quiero leerlo'

  // Libro abierto: portada, progreso, estado y acciones.
  const dialog = el('dialog', 'book-open')
  dialog.setAttribute('aria-labelledby', 'book-open-title')
  document.body.append(dialog)
  dialog.addEventListener('click', event => { if (event.target === dialog) dialog.close() })
  dialog.addEventListener('close', () => { const back = mount.querySelector(`.spine[data-route="${CSS.escape(dialog.dataset.route || '')}"]`); back?.focus() })

  const openBook = (route, origin) => {
    const entry = entries().find(e => e.route === route)
    if (!entry) return
    dialog.dataset.route = route
    dialog.replaceChildren()
    const close = el('button', 'book-open-close', '×'); close.type = 'button'; close.setAttribute('aria-label', 'Cerrar'); close.addEventListener('click', () => dialog.close())
    const cover = el('div', 'book-open-cover')
    cover.style.setProperty('--spine-color', entry.color)
    if (entry.cover) { const img = el('img'); img.src = entry.cover; img.alt = ''; img.decoding = 'async'; cover.append(img) }
    else cover.append(el('span', 'book-open-fallback', entry.title))
    const body = el('div', 'book-open-body')
    body.append(el('p', 'eyebrow', entry.author || 'La Biblioteca Filosófica'))
    const h = el('h2', null, entry.title); h.id = 'book-open-title'; body.append(h)
    if (entry.mark && entry.progress > 0) {
      body.append(el('p', 'book-open-where', `${entry.mark.chapterTitle || 'Capítulo ' + (entry.mark.chapter || 1)} · ${percent(entry.progress)} % leído`))
      const pct = percent(entry.progress)
      const bar = el('div', 'book-open-bar'); bar.setAttribute('role', 'progressbar'); bar.setAttribute('aria-valuemin', '0'); bar.setAttribute('aria-valuemax', '100'); bar.setAttribute('aria-valuenow', String(pct)); bar.setAttribute('aria-label', 'Progreso de lectura'); const fill = el('span'); fill.style.width = pct + '%'; bar.append(fill); body.append(bar)
    } else if (entry.chapters) {
      body.append(el('p', 'book-open-where', `${entry.chapters} capítulos para leer online`))
    }
    const actions = el('div', 'book-open-actions')
    const primary = el('a', 'button')
    if (entry.mark && ROUTE.test(entry.mark.route || '') && entry.state !== 'leido') { primary.href = entry.mark.route; primary.textContent = 'Continuar leyendo ↗' }
    else if (entry.read) { primary.href = entry.read; primary.textContent = entry.state === 'leido' ? 'Volver a leer ↗' : 'Empezar a leer ↗' }
    else { primary.href = entry.route; primary.textContent = 'Ver la ficha ↗' }
    actions.append(primary)
    if (primary.getAttribute('href') !== entry.route) { const ficha = el('a', 'text-link', 'Ficha y resumen'); ficha.href = entry.route; actions.append(ficha) }
    body.append(actions)
    const group = el('div', 'book-open-states'); group.setAttribute('role', 'group'); group.setAttribute('aria-label', 'Mover a la balda')
    for (const [state, label] of SHELVES) {
      const b = el('button', null, label); b.type = 'button'; b.setAttribute('aria-pressed', String(entry.state === state))
      b.addEventListener('click', () => { setState(route, state); dialog.close() })
      group.append(b)
    }
    body.append(el('p', 'book-open-label', 'Colocar en la balda'), group)
    const remove = el('button', 'book-open-remove', 'Quitar de mi biblioteca'); remove.type = 'button'
    remove.addEventListener('click', () => { removeBook(route); dialog.close() })
    body.append(remove)
    dialog.append(close, cover, body)
    if (typeof dialog.showModal === 'function') dialog.showModal(); else dialog.setAttribute('open', '')
    if (!reduced && origin && cover.animate) {
      const from = origin.getBoundingClientRect(), to = cover.getBoundingClientRect()
      if (to.width) cover.animate([
        { transform: `translate(${from.left - to.left}px, ${from.top - to.top}px) scale(${from.width / to.width}, ${from.height / to.height}) rotateY(70deg)`, opacity: .6 },
        { transform: 'none', opacity: 1 },
      ], { duration: 420, easing: 'cubic-bezier(.2,.8,.2,1)' })
    }
    track('library_open_book', { route })
  }

  const setState = (route, state) => {
    const all = states(); all[route] = state
    const saved = savedList(); if (!saved.includes(route)) saved.push(route)
    if (store(STATES, all) && store(SAVED, saved)) { track('library_move_book', { route, state }); render() } else error()
  }
  const removeBook = route => {
    const all = states(); delete all[route]
    const m = marks(); for (const [slug, mark] of Object.entries(m)) if (mark?.bookRoute === route) delete m[slug]
    if (store(STATES, all) && store(SAVED, savedList().filter(r => r !== route)) && store(MARKS, m)) { track('book_unsaved', { route }); render() } else error()
  }
  const error = () => { status.textContent = 'No se puede guardar en este navegador. Comprueba que el almacenamiento esté permitido.' }

  // Pintado de la estantería, carné de lector y logros.
  const fold = s => String(s || '').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '')
  const AVATARS = [
    { id: 'exlibris', name: 'Ex Libris', bg: '#143a2c', svg: '<svg viewBox="0 0 40 40" fill="none"><path d="M9 12c4-2 8-1 11 2 3-3 7-4 11-2v17c-4-2-8-1-11 2-3-3-7-4-11-2V12Z" stroke="#c9a75d" stroke-width="1.8" stroke-linejoin="round"/><path d="M20 14v17" stroke="#c9a75d" stroke-width="1.5"/></svg>' },
    { id: 'nocturno', name: 'Nocturno', bg: '#161015', svg: '<svg viewBox="0 0 40 40" fill="none"><path d="M12 16c0-4 3.5-7 8-7s8 3 8 7v7c0 4.5-3.5 8-8 8s-8-3.5-8-8v-7Z" stroke="#c9a75d" stroke-width="1.7"/><circle cx="16.5" cy="17" r="2.2" stroke="#c9a75d" stroke-width="1.5"/><circle cx="23.5" cy="17" r="2.2" stroke="#c9a75d" stroke-width="1.5"/><path d="m18.5 21 1.5 2 1.5-2" stroke="#c9a75d" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></svg>' },
    { id: 'platon', name: 'Platón', author: 'platon', img: '/wp-content/uploads/2023/07/platon-retrato.jpg' },
    { id: 'socrates', name: 'Sócrates', author: 'platon', img: '/wp-content/uploads/2023/07/socrates-retrato.webp', hintAuthor: 'Platón (diálogos socráticos)' },
    { id: 'nietzsche', name: 'Nietzsche', author: 'nietzsche', img: '/wp-content/uploads/2023/07/nietzche-retrato.jpg' },
    { id: 'sartre', name: 'Sartre', author: 'sartre', img: '/wp-content/uploads/2023/07/jean-paul-sartre-retrato.jpg' },
    { id: 'cervantes', name: 'Cervantes', author: 'cervantes', img: '/wp-content/uploads/2024/04/Cervantes_Jauregui.webp' },
    { id: 'borges', name: 'Borges', author: 'borges', img: '/wp-content/uploads/2023/11/borges_1975.jpg' },
    { id: 'aristoteles', name: 'Aristóteles', author: 'aristoteles', bg: '#21362c', svg: '<svg viewBox="0 0 40 40" fill="none"><path d="M12 30h16M15 30V14m10 16V14M11 14h18l-9-5-9 5Z" stroke="#c9a75d" stroke-width="1.7" stroke-linejoin="round"/></svg>' },
    { id: 'descartes', name: 'Descartes', author: 'descartes', bg: '#1c2a3a', svg: '<svg viewBox="0 0 40 40" fill="none"><circle cx="20" cy="20" r="9" stroke="#c9a75d" stroke-width="1.7"/><path d="M20 8v24M8 20h24" stroke="#c9a75d" stroke-width="1.4" stroke-linecap="round"/></svg>' },
    { id: 'voltaire', name: 'Voltaire', author: 'voltaire', bg: '#3b2818', svg: '<svg viewBox="0 0 40 40" fill="none"><path d="M20 9v22M11 15h18M12 15l-3 7h6l-3-7Zm16 0-3 7h6l-3-7Z" stroke="#c9a75d" stroke-width="1.6" stroke-linejoin="round"/></svg>' },
    { id: 'shakespeare', name: 'Shakespeare', author: 'shakespeare', bg: '#16233b', svg: '<svg viewBox="0 0 40 40" fill="none"><path d="M10 27h20l2-11-6 4-6-8-6 8-6-4 2 11Z" stroke="#c9a75d" stroke-width="1.7" stroke-linejoin="round"/><path d="M11 31h18" stroke="#c9a75d" stroke-width="1.7" stroke-linecap="round"/></svg>' },
    { id: 'shelley', name: 'Mary Shelley', author: 'shelley', bg: '#2c2238', svg: '<svg viewBox="0 0 40 40" fill="none"><path d="M22 8 12 22h8l-2 10 10-14h-8l2-10Z" stroke="#c9a75d" stroke-width="1.7" stroke-linejoin="round"/></svg>' },
    { id: 'austen', name: 'Jane Austen', author: 'austen', bg: '#4f3615', svg: '<svg viewBox="0 0 40 40" fill="none"><rect x="11" y="13" width="18" height="14" rx="2" stroke="#c9a75d" stroke-width="1.7"/><path d="m12 14 8 7 8-7" stroke="#c9a75d" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/></svg>' },
    { id: 'dostoyevski', name: 'Dostoyevski', author: 'dostoyevski', bg: '#1b2632', svg: '<svg viewBox="0 0 40 40" fill="none"><path d="M25 11a9 9 0 1 0 4 15 7.5 7.5 0 0 1-4-15Z" stroke="#c9a75d" stroke-width="1.7" stroke-linejoin="round"/><circle cx="28" cy="13" r="1.3" fill="#c9a75d"/></svg>' },
    { id: 'camus', name: 'Albert Camus', author: 'camus', bg: '#2f3a2a', svg: '<svg viewBox="0 0 40 40" fill="none"><circle cx="20" cy="20" r="6" stroke="#c9a75d" stroke-width="1.7"/><path d="M20 8v3M20 29v3M8 20h3M29 20h3M11.5 11.5l2.2 2.2M26.3 26.3l2.2 2.2M28.5 11.5l-2.2 2.2M13.7 26.3l-2.2 2.2" stroke="#c9a75d" stroke-width="1.5" stroke-linecap="round"/></svg>' },
  ]
  const isAvatarUnlocked = (item, list) => !item.author || list.some(e => fold(e.author).includes(item.author) && (e.state === 'leido' || e.progress > 0 || Boolean(e.mark)))
  const getAvatarId = () => { try { const v = localStorage.getItem(AVATAR); return AVATARS.some(a => a.id === v) ? v : 'exlibris' } catch { return 'exlibris' } }
  const setAvatarId = id => { try { localStorage.setItem(AVATAR, id); window.dispatchEvent(new Event('biblioteca:local-change')) } catch {} }
  let pickerOpen = false
  let lockedHint = null
  let activeTab = 'shelves'
  let suggestQuery = ''

  const readerCard = el('section', 'reader-card')
  const suggest = el('section', 'bookcase-suggest'); suggest.hidden = true
  const deskNav = el('div', 'desk-tabs'); deskNav.setAttribute('role', 'tablist'); deskNav.setAttribute('aria-label', 'Secciones de tu escritorio')
  const questStrip = el('div', 'desk-quest-strip')
  const status = el('p', 'bookcase-status'); status.setAttribute('role', 'status')
  const resume = el('section', 'bookcase-resume'); resume.hidden = true
  const empty = el('div', 'library-empty')
  empty.hidden = true
  empty.append(el('h2', null, 'Una estantería por llenar.'), el('p', null, 'Guarda cualquiera de los libros sugeridos arriba o abre una ficha del catálogo para empezar.'))
  const shelves = el('div', 'bookcase-shelves')
  const routeNode = document.querySelector('[data-dashboard-route]')
  const badges = el('section', 'bookcase-badges')
  const panelShelves = el('div', 'desk-panel'); panelShelves.dataset.panel = 'shelves'
  const panelBadges = el('div', 'desk-panel'); panelBadges.dataset.panel = 'badges'
  panelShelves.append(questStrip, resume, empty, shelves)
  if (routeNode) panelBadges.append(routeNode)
  panelBadges.append(badges)
  mount.replaceChildren(readerCard, suggest, deskNav, status, panelShelves, panelBadges)

  const render = () => {
    const list = entries()
    const counts = { leyendo: 0, quiero: 0, leido: 0 }
    for (const e of list) counts[e.state]++
    const summaryText = list.length
      ? `${counts.leyendo} leyendo · ${counts.quiero} por leer · ${counts.leido} ${counts.leido === 1 ? 'leído' : 'leídos'}`
      : 'Aún no tienes libros en tu estantería'
    status.textContent = ''
    status.hidden = true
    empty.hidden = list.length > 0

    // Carné de lector + selector de avatar literario con retratos desbloqueables.
    const foundAvatar = AVATARS.find(a => a.id === getAvatarId()) || AVATARS[0]
    const avatar = isAvatarUnlocked(foundAvatar, list) ? foundAvatar : AVATARS[0]
    const unlockedAvatars = AVATARS.filter(a => isAvatarUnlocked(a, list)).length
    const rank = counts.leido >= 3 ? 'Gran lector' : list.length >= 5 ? 'Coleccionista literario' : list.length >= 1 ? 'Lector habitual' : 'Lector curioso'
    const routeSteps = load(ROUTE_INTRO, [])
    const completedRoute = Array.isArray(routeSteps) && routeSteps.length >= 5
    const achievements = [
      { title: 'Primer volumen', desc: 'Guarda tu primer libro en la estantería', done: list.length >= 1, meta: `${Math.min(list.length, 1)}/1`, pct: Math.min(list.length, 1) * 100 },
      { title: 'Lectura en marcha', desc: 'Supera el 10 % de una obra online', done: list.some(e => e.progress >= 0.1), meta: list.some(e => e.progress >= 0.1) ? 'Conseguido' : `${Math.round(Math.max(0, ...list.map(e => e.progress || 0)) * 100)} %`, pct: list.some(e => e.progress >= 0.1) ? 100 : Math.round(Math.min(1, Math.max(0, ...list.map(e => e.progress || 0)) / 0.1) * 100) },
      { title: 'Primera obra terminada', desc: 'Marca un libro como leído o complétalo', done: counts.leido >= 1, meta: `${Math.min(counts.leido, 1)}/1`, pct: Math.min(counts.leido, 1) * 100 },
      { title: 'Estantería propia', desc: 'Reúne 5 libros en tu biblioteca', done: list.length >= 5, meta: `${Math.min(list.length, 5)}/5`, pct: Math.round((Math.min(list.length, 5) / 5) * 100) },
      { title: 'Gran lector', desc: 'Termina 3 obras de tu biblioteca', done: counts.leido >= 3, meta: `${Math.min(counts.leido, 3)}/3`, pct: Math.round((Math.min(counts.leido, 3) / 3) * 100) },
      { title: 'Explorador de rutas', desc: 'Completa una ruta de lectura guiada', done: completedRoute, meta: `${Array.isArray(routeSteps) ? Math.min(routeSteps.length, 5) : 0}/5`, pct: Math.round(((Array.isArray(routeSteps) ? Math.min(routeSteps.length, 5) : 0) / 5) * 100) },
    ]
    const unlocked = achievements.filter(a => a.done).length
    const xp = list.length * 20 + counts.leido * 40 + unlocked * 30 + (Array.isArray(routeSteps) ? routeSteps.length : 0) * 15
    const level = Math.floor(xp / 100) + 1
    const levelXp = xp % 100
    const nextLabel = `Nivel ${level + 1}`
    readerCard.replaceChildren()
    const cardHead = el('div', 'reader-card-head')
    const avatarWrap = el('div', 'reader-avatar')
    if (avatar.img) {
      const img = el('img'); img.src = avatar.img; img.alt = avatar.name; img.decoding = 'async'; avatarWrap.append(img)
    } else {
      avatarWrap.style.background = avatar.bg; avatarWrap.innerHTML = avatar.svg
    }
    const cardInfo = el('div', 'reader-card-info')
    cardInfo.append(el('p', 'eyebrow', `Carné de lector · ${avatar.name} · Nivel ${level}`), el('h2', 'reader-card-rank', rank), el('p', 'reader-card-summary', summaryText))
    const xpWrap = el('div', 'reader-xp')
    const xpBar = el('div', 'reader-xp-bar'); xpBar.setAttribute('role', 'progressbar'); xpBar.setAttribute('aria-valuemin', '0'); xpBar.setAttribute('aria-valuemax', '100'); xpBar.setAttribute('aria-valuenow', String(levelXp)); xpBar.setAttribute('aria-label', 'Experiencia del lector')
    const xpFill = el('span'); xpFill.style.width = `${levelXp}%`; xpBar.append(xpFill)
    xpWrap.append(xpBar, el('span', 'reader-xp-label', `${xp} XP · ${100 - levelXp} XP para ${nextLabel}`))
    cardInfo.append(xpWrap)
    const stats = el('div', 'reader-stats')
    for (const [val, lbl, targetTab] of [[counts.leyendo, 'Leyendo', 'shelves'], [counts.quiero, 'Por leer', 'shelves'], [counts.leido, 'Leídos', 'shelves'], [`${unlocked}/${achievements.length}`, 'Sellos', 'badges']]) {
      const stat = el('button', 'reader-stat'); stat.type = 'button'
      stat.append(el('strong', null, String(val)), el('span', null, lbl))
      stat.addEventListener('click', () => { activeTab = targetTab; render() })
      stats.append(stat)
    }
    cardInfo.append(stats)
    const togglePicker = el('button', 'reader-avatar-btn', pickerOpen ? 'Cerrar avatares' : `Avatares (${unlockedAvatars}/${AVATARS.length})`)
    togglePicker.type = 'button'; togglePicker.setAttribute('aria-expanded', String(pickerOpen))
    togglePicker.addEventListener('click', () => { pickerOpen = !pickerOpen; lockedHint = null; render() })
    cardHead.append(avatarWrap, cardInfo, togglePicker)
    readerCard.append(cardHead)
    if (pickerOpen) {
      const picker = el('div', 'avatar-picker'); picker.setAttribute('role', 'group'); picker.setAttribute('aria-label', 'Elige tu avatar literario')
      for (const item of AVATARS) {
        const canUse = isAvatarUnlocked(item, list)
        const btn = el('button', canUse ? 'avatar-option' : 'avatar-option is-locked'); btn.type = 'button'
        btn.setAttribute('aria-pressed', String(item.id === avatar.id))
        if (!canUse) btn.setAttribute('aria-disabled', 'true')
        const icon = el('span', 'avatar-option-icon')
        if (item.img) {
          const img = el('img'); img.src = item.img; img.alt = ''; img.loading = 'lazy'; img.decoding = 'async'; icon.append(img)
        } else {
          icon.style.background = item.bg; icon.innerHTML = item.svg
        }
        const meta = el('span', 'avatar-option-text')
        meta.append(el('strong', null, item.name))
        if (!canUse) meta.append(el('small', null, 'Lee 1 obra suya'))
        btn.append(icon, meta)
        if (!canUse) btn.append(el('span', 'avatar-lock', '🔒'))
        btn.addEventListener('click', () => {
          if (canUse) { setAvatarId(item.id); lockedHint = null; pickerOpen = false; render() }
          else { lockedHint = item; render() }
        })
        picker.append(btn)
      }
      readerCard.append(picker)
      if (lockedHint) {
        const hintBar = el('div', 'avatar-unlock-hint')
        const targetQuery = lockedHint.id === 'socrates' ? 'Platón' : lockedHint.name
        hintBar.append(el('span', null, `Para desbloquear a ${lockedHint.name}, lee al menos una obra de ${lockedHint.hintAuthor || lockedHint.name} en la web.`))
        const link = el('a', null, `Ver obras de ${targetQuery} ↗`); link.href = `/biblioteca/?q=${encodeURIComponent(targetQuery)}`
        hintBar.append(link)
        readerCard.append(hintBar)
      }
    }

    // Pestañas interactivas del escritorio (Estantería / Sellos y ruta) y cinta de próximo reto.
    deskNav.replaceChildren()
    const tabs = [
      ['shelves', `Mi estantería (${list.length})`],
      ['badges', `Sellos y ruta (${unlocked}/${achievements.length})`],
    ]
    for (const [id, label] of tabs) {
      const tab = el('button', 'desk-tab', label); tab.type = 'button'; tab.setAttribute('role', 'tab')
      tab.setAttribute('aria-selected', String(activeTab === id))
      tab.addEventListener('click', () => { activeTab = id; render() })
      deskNav.append(tab)
    }
    panelShelves.hidden = activeTab !== 'shelves'
    panelBadges.hidden = activeTab !== 'badges'

    const nextSeal = achievements.find(a => !a.done)
    questStrip.replaceChildren()
    questStrip.hidden = !nextSeal
    if (nextSeal) {
      const qText = el('span', null, `Próximo sello: ${nextSeal.title} (${nextSeal.meta})`)
      const qBtn = el('button', 'desk-quest-btn', 'Ver sellos y ruta →'); qBtn.type = 'button'
      qBtn.addEventListener('click', () => { activeTab = 'badges'; render() })
      questStrip.append(qText, qBtn)
    }

    // Continuar leyendo: el último libro abierto en el lector.
    const last = list.filter(e => e.state === 'leyendo' && e.mark && ROUTE.test(e.mark.route || '')).sort((a, b) => b.updated - a.updated)[0]
    resume.replaceChildren(); resume.hidden = !last
    if (last) {
      const cover = el('div', 'bookcase-resume-cover'); cover.style.setProperty('--spine-color', last.color)
      if (last.cover) { const img = el('img'); img.src = last.cover; img.alt = ''; img.decoding = 'async'; cover.append(img) }
      const text = el('div', 'bookcase-resume-text')
      text.append(el('p', 'eyebrow', 'Seguir leyendo'), el('h2', null, last.title),
        el('p', null, `${last.mark.chapterTitle || ''} · ${percent(last.progress)} % leído`))
      const pct = percent(last.progress)
      const bar = el('div', 'book-open-bar'); bar.setAttribute('role', 'progressbar'); bar.setAttribute('aria-valuemin', '0'); bar.setAttribute('aria-valuemax', '100'); bar.setAttribute('aria-valuenow', String(pct)); bar.setAttribute('aria-label', 'Progreso de lectura'); const fill = el('span'); fill.style.width = pct + '%'; bar.append(fill)
      const go = el('a', 'button', 'Continuar ↗'); go.href = last.mark.route
      text.append(bar, go)
      resume.append(cover, text)
    }

    shelves.replaceChildren()
    for (const [state, label, hint] of SHELVES) {
      const items = list.filter(e => e.state === state)
        .sort((a, b) => state === 'leyendo' ? b.updated - a.updated : a.title.localeCompare(b.title, 'es'))
      if (!list.length) continue
      const section = el('section', 'bookcase-shelf'); section.dataset.state = state
      const head = el('header'); head.append(el('h2', null, label), el('span', 'count', String(items.length)))
      const row = el('div', 'bookcase-row'); row.dataset.state = state
      row.setAttribute('aria-label', `${label}: ${items.length} ${items.length === 1 ? 'libro' : 'libros'}`)
      if (items.length) for (const item of items) row.append(spine(item))
      else row.append(el('p', 'bookcase-hint', hint + ' Pulsa un libro y elige esta balda (o arrástralo en ordenador).'))
      section.append(head, row)
      shelves.append(section)
    }

    // Vitrina de sellos y logros de lectura.
    badges.replaceChildren()
    const badgesHead = el('header')
    badgesHead.append(el('h2', null, 'Sellos de lectura'), el('span', 'count', `${unlocked} de ${achievements.length} conseguidos`))
    const badgesGrid = el('ul', 'badges-grid')
    for (const a of achievements) {
      const li = el('li', a.done ? 'badge-card is-unlocked' : 'badge-card')
      const seal = el('span', 'badge-seal', a.done ? '✦' : '✧'); seal.setAttribute('aria-hidden', 'true')
      const body = el('div', 'badge-body')
      const bar = el('div', 'badge-progress'); const fill = el('span'); fill.style.width = `${a.pct}%`; bar.append(fill)
      body.append(el('strong', null, a.title), el('p', null, a.desc), bar)
      li.append(seal, body, el('span', 'badge-meta', a.meta))
      badgesGrid.append(li)
    }
    badges.append(badgesHead, badgesGrid)

    // Sugerencias para llenar la estantería: lecturas online con buscador rápido.
    suggest.replaceChildren()
    const mine = new Set(list.map(e => e.route))
    const pool = catalog.filter(b => b.read && !mine.has(b.route))
    suggest.hidden = !pool.length
    if (pool.length) {
      const day = Math.floor(Date.now() / 864e5)
      const head = el('header')
      head.append(el('h2', null, list.length ? 'Añade a tu estantería' : 'Empieza por uno de estos'))
      const searchBox = el('input', 'desk-suggest-search'); searchBox.type = 'search'; searchBox.placeholder = 'Filtrar por título o autor…'; searchBox.value = suggestQuery; searchBox.setAttribute('aria-label', 'Filtrar libros sugeridos')
      const resultsWrap = el('div', 'desk-suggest-results')
      const renderSuggestResults = () => {
        const q = fold(suggestQuery.trim())
        const filtered = q
          ? pool.filter(b => fold(`${b.title} ${b.author}`).includes(q)).slice(0, 12)
          : pool.map(b => [hash(b.route + day), b]).sort((a, b) => a[0] - b[0]).slice(0, 6).map(x => x[1])
        resultsWrap.replaceChildren()
        if (!filtered.length) {
          resultsWrap.append(el('p', 'bookcase-hint', 'No hay coincidencias con ese filtro. Prueba otro título o autor.'))
          return
        }
        const grid = el('ul', 'bookcase-suggest-grid')
        for (const b of filtered) {
          const li = el('li'); const a = el('a'); a.href = b.route
          const figure = el('span', 'bookcase-suggest-cover'); figure.style.setProperty('--spine-color', b.color || PALETTE[hash(b.route) % PALETTE.length])
          if (b.cover) { const img = el('img'); img.src = b.cover; img.alt = ''; img.loading = 'lazy'; img.decoding = 'async'; figure.append(img) }
          a.append(figure, el('strong', null, b.title), el('span', null, b.author))
          const add = el('button', 'bookcase-add', '+ Quiero leer'); add.type = 'button'; add.setAttribute('aria-label', `Añadir ${b.title} a la balda Quiero leer`)
          add.addEventListener('click', () => { setState(b.route, 'quiero'); activeTab = 'shelves'; render() })
          li.append(a, add); grid.append(li)
        }
        resultsWrap.append(grid)
      }
      searchBox.addEventListener('input', e => {
        suggestQuery = e.target.value
        renderSuggestResults()
      })
      head.append(searchBox)
      suggest.append(head, resultsWrap)
      renderSuggestResults()
    }
  }

  // Abrir un libro y arrastrarlo de una balda a otra.
  mount.addEventListener('click', event => {
    const target = event.target.closest('.spine')
    if (target) openBook(target.dataset.route, target)
  })
  let dragging = null
  mount.addEventListener('dragstart', event => {
    const target = event.target.closest('.spine'); if (!target) return
    dragging = target.dataset.route; event.dataTransfer.effectAllowed = 'move'; event.dataTransfer.setData('text/plain', dragging)
    target.classList.add('is-dragging')
  })
  mount.addEventListener('dragend', event => { event.target.closest?.('.spine')?.classList.remove('is-dragging'); dragging = null; mount.querySelectorAll('.is-over').forEach(n => n.classList.remove('is-over')) })
  mount.addEventListener('dragover', event => {
    const row = event.target.closest('.bookcase-row'); if (!row || !dragging) return
    event.preventDefault(); mount.querySelectorAll('.is-over').forEach(n => n !== row && n.classList.remove('is-over')); row.classList.add('is-over')
  })
  mount.addEventListener('drop', event => {
    const row = event.target.closest('.bookcase-row'); if (!row || !dragging) return
    event.preventDefault(); setState(dragging, row.dataset.state)
  })
  addEventListener('storage', event => { if ([SAVED, MARKS, STATES, null].includes(event.key)) render() })
  addEventListener('biblioteca:synced', render)

  status.textContent = 'Cargando tu estantería…'
  fetch('/catalogo-libros.json')
    .then(response => response.ok ? response.json() : [])
    .catch(() => [])
    .then(data => {
      catalog = Array.isArray(data) ? data : []
      for (const book of catalog) byRoute.set(book.route, book)
      render()
    })
})()
