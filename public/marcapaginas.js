// «Guarda tu marcapáginas»: en las páginas de lectura (/leer/…), al terminar un capítulo, invita a guardar
// el progreso en una cuenta con Google para seguir en otro dispositivo. Sin cuenta, todo sigue en localStorage.
// - Con sesión iniciada (biblioteca.auth.active), carga la sincronización para que el progreso suba solo.
// - Sin sesión, lo muestra al terminar el capítulo (chapter_complete de biblioteca.js) o, desde el segundo capítulo
//   abierto, tras 40 segundos de lectura. Una vez por página; cerrarlo lo calla 30 días.
;(() => {
  const AUTH_HINT = 'biblioteca.auth.active'
  const DISMISS = 'biblioteca.marcapaginas.dismissed'
  const DAYS_30 = 30 * 24 * 60 * 60 * 1000
  const get = (key) => { try { return localStorage.getItem(key) } catch { return null } }
  const set = (key, value) => { try { localStorage.setItem(key, value) } catch {} }
  const track = (name, params) => window.bibliotecaTrack?.(name, params)

  const loadScript = (src) => new Promise((resolve, reject) => {
    if (document.querySelector(`script[src="${src}"]`)) return resolve()
    const script = Object.assign(document.createElement('script'), { src, async: true })
    script.onload = resolve
    script.onerror = reject
    document.head.append(script)
  })
  // supabase-config.js define la configuración; sync-biblioteca.js la usa y expone window.bibliotecaAuth.
  const loadSync = () => window.bibliotecaLoadAuth ? window.bibliotecaLoadAuth()
    : loadScript('/supabase-config.js?v=a499adcf').then(() => loadScript('/sync-biblioteca.js?v=e531a07a'))
  const authReady = () => new Promise((resolve) => {
    const started = Date.now()
    const check = () => window.bibliotecaAuth ? resolve(window.bibliotecaAuth)
      : Date.now() - started > 15000 ? resolve(null) : setTimeout(check, 150)
    check()
  })

  if (get(AUTH_HINT) === '1') { loadSync().catch(() => {}); return }
  if (Number(get(DISMISS) || 0) > Date.now()) return

  const style = `
.bookmark-prompt{position:fixed;z-index:60;right:16px;bottom:16px;max-width:380px;padding:18px 20px 16px;border-radius:16px;
  background:var(--paper,#f7f4ee);color:var(--ink,#1f1a17);border:1px solid var(--rule,#d8d3ca);
  box-shadow:0 18px 50px rgba(20,16,12,.18);font:400 15px/1.45 Inter,system-ui,sans-serif;
  transform:translateY(12px);opacity:0;transition:transform .3s ease,opacity .3s ease}
.bookmark-prompt.is-open{transform:none;opacity:1}
.bookmark-prompt .eyebrow{margin:0 0 4px;font:600 11px/1.2 Inter,sans-serif;letter-spacing:.1em;text-transform:uppercase;color:var(--forest,#064c37)}
.bookmark-prompt h2{margin:0 0 6px;font:600 19px/1.25 var(--font-heldane-display,Georgia),Georgia,serif}
.bookmark-prompt p{margin:0 0 12px}
.bookmark-prompt-actions{display:flex;flex-wrap:wrap;align-items:center;gap:10px 14px}
.bookmark-prompt-actions a,.bookmark-prompt-close{font-size:14px;color:var(--muted,#6b6360)}
.bookmark-prompt-close{position:absolute;top:8px;right:10px;border:0;background:none;font-size:22px;line-height:1;cursor:pointer;padding:4px}
.bookmark-prompt-status{min-height:1em;margin:10px 0 0;font-size:13px;color:var(--muted,#6b6360)}
body[data-paper=noir] .bookmark-prompt{background:#1d2421;color:#e9ece8;border-color:#33403a}
@media (max-width:700px){.bookmark-prompt{left:8px;right:8px;bottom:8px;max-width:none}}
@media (prefers-reduced-motion:reduce){.bookmark-prompt{transition:none}}`

  const show = () => {
    if (document.querySelector('.bookmark-prompt')) return
    document.head.append(Object.assign(document.createElement('style'), { textContent: style }))
    const box = document.createElement('aside')
    box.className = 'bookmark-prompt'
    box.setAttribute('aria-label', 'Guardar el marcapáginas en tu cuenta')
    box.innerHTML = '<button class="bookmark-prompt-close" type="button" aria-label="Cerrar">×</button>'
      + '<p class="eyebrow">Marcapáginas · gratis</p><h2>No pierdas por dónde vas</h2>'
      + '<p>Ahora tu punto de lectura solo está en este navegador. Entra con Google y sigue donde lo dejaste en el móvil o en el ordenador. Sin contraseña.</p>'
      + '<div class="bookmark-prompt-actions"><div data-bookmark-google></div>'
      + '<a href="/mi-biblioteca/" data-bookmark-more>Usar mi correo</a></div>'
      + '<p class="bookmark-prompt-status" role="status" aria-live="polite"></p>'
    document.body.append(box)
    requestAnimationFrame(() => box.classList.add('is-open'))
    track('login_prompt_view', { location: 'lector' })

    const status = box.querySelector('.bookmark-prompt-status')
    const close = (reason) => {
      box.classList.remove('is-open')
      setTimeout(() => box.remove(), 300)
      if (reason === 'dismiss') { set(DISMISS, String(Date.now() + DAYS_30)); track('login_prompt_dismiss', { location: 'lector' }) }
    }
    box.querySelector('.bookmark-prompt-close').addEventListener('click', () => close('dismiss'))
    box.querySelector('[data-bookmark-more]').addEventListener('click', () => track('login_prompt_more', { location: 'lector' }))
    window.addEventListener('biblioteca:auth-status', (event) => {
      status.textContent = event.detail.text
      if (event.detail.user && /sincronizada/.test(event.detail.text)) {
        status.textContent = 'Listo: tu marcapáginas ya está en tu cuenta.'
        setTimeout(() => close('done'), 2500)
      }
    })
    loadSync().then(authReady).then((auth) => {
      if (!auth) throw new Error('sin auth')
      return auth.renderGoogle(box.querySelector('[data-bookmark-google]'), 'lector')
    }).then((ok) => {
      // Sin botón de Google (bloqueado o sin configurar), queda el enlace a /mi-biblioteca/.
      if (!ok) box.querySelector('[data-bookmark-more]').textContent = 'Guardar en mi cuenta ↗'
    }).catch(() => { box.querySelector('[data-bookmark-more]').textContent = 'Guardar en mi cuenta ↗' })
  }

  window.addEventListener('biblioteca:analytics', (event) => {
    if (event.detail?.event === 'chapter_complete') setTimeout(show, 600)
  })
  const SEEN = 'biblioteca.capitulos-abiertos'
  const opened = Number(get(SEEN) || 0) + 1
  set(SEEN, String(opened))
  if (opened >= 2) {
    // Cuenta solo el tiempo con la pestaña visible.
    let ms = 0
    const timer = setInterval(() => {
      if (document.visibilityState === 'visible') ms += 1000
      if (ms >= 40000) { clearInterval(timer); show() }
    }, 1000)
  }
})()
