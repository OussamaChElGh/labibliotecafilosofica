// Sincronización opcional de «Mi biblioteca» con Supabase Auth + Postgres (RLS).
// Quienes no inicien sesión siguen usando localStorage sin cambios.
(async () => {
  const cfg = window.BIBLIOTECA_SUPABASE || {};
  const mount = document.querySelector('[data-auth-panel]');
  const deviceNote = document.querySelector('.device-note');
  const AUTH_HINT = 'biblioteca.auth.active';
  const KEYS = {
    saved: 'biblioteca.saved-books.v1',
    marks: 'biblioteca.lectura.v1',
    states: 'biblioteca.estados.v1',
    routeIntro: 'biblioteca.route.intro-filosofia.v1',
    avatar: 'biblioteca.avatar.v1',
  };
  const ROUTE_RE = /^\/[\w%\-/.]+\/$/;
  const VALID_STATES = new Set(['leyendo', 'quiero', 'leido']);
  // Eventos de GA4 (biblioteca.js define bibliotecaTrack; si aún no ha cargado, gtag directo).
  const track = (name, params = {}) => {
    if (window.bibliotecaTrack) return window.bibliotecaTrack(name, params);
    try { if (typeof window.gtag === 'function') window.gtag('event', name, params); } catch {}
  };
  let loginMethod = '';
  let promptSeen = false;

  const readJson = (key, fallback) => {
    try {
      const v = JSON.parse(localStorage.getItem(key) || 'null');
      return v ?? fallback;
    } catch { return fallback; }
  };

  const readLocal = () => {
    const savedRaw = readJson(KEYS.saved, []);
    const saved = Array.isArray(savedRaw)
      ? [...new Set(savedRaw.filter(r => typeof r === 'string' && ROUTE_RE.test(r)))]
      : [];
    const marksRaw = readJson(KEYS.marks, {});
    const marks = marksRaw && typeof marksRaw === 'object' && !Array.isArray(marksRaw) ? marksRaw : {};
    const statesRaw = readJson(KEYS.states, {});
    const states = {};
    if (statesRaw && typeof statesRaw === 'object' && !Array.isArray(statesRaw)) {
      for (const [k, v] of Object.entries(statesRaw)) {
        if (ROUTE_RE.test(k) && VALID_STATES.has(v)) states[k] = v;
      }
    }
    const introRaw = readJson(KEYS.routeIntro, []);
    const intro = Array.isArray(introRaw)
      ? [...new Set(introRaw.filter(n => Number.isInteger(n) && n >= 0))].sort((a, b) => a - b)
      : [];
    let avatar = '';
    try { avatar = localStorage.getItem(KEYS.avatar) || ''; } catch {}
    return {
      saved_books: saved,
      reading_marks: marks,
      book_states: states,
      reading_routes: { 'intro-filosofia': intro, ...(avatar ? { _avatar: avatar } : {}) },
    };
  };

  const writeLocal = (snapshot) => {
    try {
      localStorage.setItem(KEYS.saved, JSON.stringify(snapshot.saved_books || []));
      localStorage.setItem(KEYS.marks, JSON.stringify(snapshot.reading_marks || {}));
      localStorage.setItem(KEYS.states, JSON.stringify(snapshot.book_states || {}));
      const intro = snapshot.reading_routes?.['intro-filosofia'];
      if (Array.isArray(intro)) localStorage.setItem(KEYS.routeIntro, JSON.stringify(intro));
      if (typeof snapshot.reading_routes?._avatar === 'string' && snapshot.reading_routes._avatar) {
        localStorage.setItem(KEYS.avatar, snapshot.reading_routes._avatar);
      }
      window.dispatchEvent(new Event('biblioteca:synced'));
    } catch {}
  };

  const mergeSnapshots = (local, remote) => {
    const saved = [...new Set([...(remote?.saved_books || []), ...(local.saved_books || [])])]
      .filter(r => typeof r === 'string' && ROUTE_RE.test(r));

    const marks = { ...(remote?.reading_marks || {}) };
    for (const [slug, mark] of Object.entries(local.reading_marks || {})) {
      if (!mark || typeof mark !== 'object') continue;
      const prev = marks[slug];
      if (!prev || (Number(mark.updated) || 0) >= (Number(prev.updated) || 0)) {
        marks[slug] = mark;
      }
    }

    const states = { ...(remote?.book_states || {}), ...(local.book_states || {}) };
    for (const [k, v] of Object.entries(states)) {
      if (!ROUTE_RE.test(k) || !VALID_STATES.has(v)) delete states[k];
    }

    const remoteIntro = Array.isArray(remote?.reading_routes?.['intro-filosofia']) ? remote.reading_routes['intro-filosofia'] : [];
    const localIntro = Array.isArray(local.reading_routes?.['intro-filosofia']) ? local.reading_routes['intro-filosofia'] : [];
    const intro = [...new Set([...remoteIntro, ...localIntro])].filter(n => Number.isInteger(n) && n >= 0).sort((a, b) => a - b);
    const avatar = local.reading_routes?._avatar || remote?.reading_routes?._avatar || '';

    return {
      saved_books: saved,
      reading_marks: marks,
      book_states: states,
      reading_routes: { 'intro-filosofia': intro, ...(avatar ? { _avatar: avatar } : {}) },
    };
  };

  if (!cfg.url || !cfg.anonKey) {
    if (mount) {
      mount.hidden = false;
      const msg = mount.querySelector('[data-auth-status]');
      const form = mount.querySelector('[data-auth-form]');
      const googleBtn = mount.querySelector('[data-auth-google]');
      if (form) form.hidden = true;
      if (googleBtn) googleBtn.hidden = true;
      if (msg) msg.textContent = 'Sincronización entre dispositivos en preparación. Mientras tanto, tu biblioteca se guarda en este navegador.';
    }
    return;
  }

  let createClient;
  try {
    ({ createClient } = await import('https://cdn.jsdelivr.net/npm/@supabase/supabase-js@2/+esm'));
  } catch {
    return;
  }

  const supabase = createClient(cfg.url, cfg.anonKey, {
    auth: { persistSession: true, autoRefreshToken: true, detectSessionInUrl: true },
  });

  let currentUser = null;
  let syncTimer = null;
  let dirty = false;
  let hydrated = false;

  const setStatus = (text) => {
    window.dispatchEvent(new CustomEvent('biblioteca:auth-status', { detail: { text, user: !!currentUser } }));
    const el = mount?.querySelector('[data-auth-status]');
    if (el) el.textContent = text;
  };

  const pushSnapshot = async () => {
    if (!currentUser) return;
    dirty = false;
    setStatus('Sincronizando…');
    const local = readLocal();
    const { error } = await supabase.from('user_library').upsert({
      user_id: currentUser.id,
      ...local,
      updated_at: new Date().toISOString(),
    }, { onConflict: 'user_id' });
    setStatus(error ? 'No se pudo sincronizar ahora; tus cambios siguen guardados aquí.' : 'Biblioteca sincronizada con tu cuenta.');
  };

  const schedulePush = () => {
    if (!currentUser || !hydrated) return;
    dirty = true;
    clearTimeout(syncTimer);
    syncTimer = setTimeout(pushSnapshot, 1000);
  };

  window.addEventListener('biblioteca:local-change', schedulePush);
  window.addEventListener('pagehide', () => {
    if (dirty && currentUser) pushSnapshot();
  });

  const renderPanel = (user) => {
    if (!mount) return;
    mount.hidden = false;
    const guestBox = mount.querySelector('[data-auth-guest]');
    const userBox = mount.querySelector('[data-auth-user]');
    const emailLabel = mount.querySelector('[data-auth-email]');
    if (user) {
      if (guestBox) guestBox.hidden = true;
      if (userBox) userBox.hidden = false;
      if (emailLabel) emailLabel.textContent = user.email || 'Cuenta conectada';
      if (deviceNote) deviceNote.textContent = 'Tu estantería y progreso de lectura se sincronizan automáticamente con tu cuenta.';
    } else {
      if (guestBox) guestBox.hidden = false;
      if (userBox) userBox.hidden = true;
      if (!promptSeen) { promptSeen = true; track('login_prompt_view', { location: location.pathname }); }
      if (deviceNote) deviceNote.textContent = 'Se guarda solo en este navegador y dispositivo. Inicia sesión para sincronizarlo en la nube.';
    }
  };

  const hydrateUser = async (user) => {
    currentUser = user || null;
    if (currentUser) {
      // Inicio de sesión nuevo en este navegador (también al volver del enlace del correo o de Google).
      let known = false;
      try { known = localStorage.getItem(AUTH_HINT) === '1'; } catch {}
      if (!known) track('login', { method: loginMethod || currentUser.app_metadata?.provider || 'desconocido' });
      try { localStorage.setItem(AUTH_HINT, '1'); } catch {}
    } else {
      try { localStorage.removeItem(AUTH_HINT); } catch {}
      hydrated = false;
      renderPanel(null);
      return;
    }

    renderPanel(currentUser);
    setStatus('Cargando tu biblioteca…');
    const { data: remote, error } = await supabase
      .from('user_library')
      .select('saved_books, reading_marks, book_states, reading_routes')
      .eq('user_id', currentUser.id)
      .maybeSingle();

    if (error) {
      hydrated = true;
      setStatus('Sesión iniciada. No se pudo leer la nube en este momento.');
      return;
    }

    const merged = mergeSnapshots(readLocal(), remote);
    writeLocal(merged);
    hydrated = true;

    await supabase.from('user_library').upsert({
      user_id: currentUser.id,
      ...merged,
      updated_at: new Date().toISOString(),
    }, { onConflict: 'user_id' });

    setStatus('Biblioteca sincronizada con tu cuenta.');
  };

  // Botón de Google (Identity Services) en cualquier contenedor: el panel de /mi-biblioteca/ o el aviso
  // «Guarda tu marcapáginas» del lector (marcapaginas.js). El inicio de sesión no sale de la página.
  const makeNonce = async () => {
    const bytes = new Uint8Array(16);
    crypto.getRandomValues(bytes);
    const raw = [...bytes].map(b => b.toString(16).padStart(2, '0')).join('');
    const hashBuf = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(raw));
    const hashed = [...new Uint8Array(hashBuf)].map(b => b.toString(16).padStart(2, '0')).join('');
    return { raw, hashed };
  };
  const loadGsi = () => new Promise((resolve, reject) => {
    if (window.google?.accounts?.id) return resolve();
    const s = document.createElement('script');
    s.src = 'https://accounts.google.com/gsi/client';
    s.async = true;
    s.onload = resolve;
    s.onerror = reject;
    document.head.append(s);
  });
  // Google Identity Services: un solo initialize por página (el botón y One Tap comparten la llamada de vuelta).
  let gsiReady = null;
  const initGoogle = (place) => {
    if (!cfg.googleClientId) return Promise.resolve(false);
    gsiReady ||= Promise.all([makeNonce(), loadGsi()]).then(([{ raw, hashed }]) => {
    window.google.accounts.id.initialize({
      use_fedcm_for_prompt: true,
      cancel_on_tap_outside: false,
      client_id: cfg.googleClientId,
      nonce: hashed,
      callback: async (response) => {
        loginMethod = 'google';
        track('login_start', { method: 'google', location: place });
        setStatus('Iniciando sesión con Google…');
        const { error } = await supabase.auth.signInWithIdToken({
          provider: 'google',
          token: response.credential,
          nonce: raw,
        });
        if (error) { setStatus('No se pudo iniciar sesión con Google.'); track('login_error', { method: 'google' }); }
      },
    });
    return true;
    });
    return gsiReady;
  };
  const renderGoogle = async (slot, place = location.pathname) => {
    if (!slot || !(await initGoogle(place))) return false;
    window.google.accounts.id.renderButton(slot, {
      theme: 'outline',
      size: 'large',
      shape: 'pill',
      text: 'continue_with',
      locale: 'es',
    });
    slot.hidden = false;
    return true;
  };
  // One Tap: el aviso de Google «Continuar como…» en la esquina. Google limita por su cuenta cuántas veces sale.
  const oneTap = async (place = 'one_tap') => {
    if (currentUser || !(await initGoogle(place))) return false;
    window.google.accounts.id.prompt();
    track('login_prompt_view', { location: place });
    return true;
  };
  window.bibliotecaAuth = { renderGoogle, oneTap, user: () => currentUser };

  if (mount) {
    const googleBtn = mount.querySelector('[data-auth-google]');
    const googleSlot = mount.querySelector('[data-auth-google-slot]');
    const form = mount.querySelector('[data-auth-form]');
    const emailInput = form?.querySelector('input[type="email"]');
    const logoutBtn = mount.querySelector('[data-auth-logout]');

    if (cfg.googleClientId && googleSlot) {
      renderGoogle(googleSlot).then((ok) => { if (ok && googleBtn) googleBtn.hidden = true; }).catch(() => {});
    } else {
      googleBtn?.addEventListener('click', async () => {
        track('login_start', { method: 'google_oauth', location: location.pathname });
        setStatus('Redirigiendo a Google…');
        const { error } = await supabase.auth.signInWithOAuth({
          provider: 'google',
          options: { redirectTo: `${location.origin}/mi-biblioteca/` },
        });
        if (error) setStatus('No se pudo iniciar sesión con Google.');
      });
    }

    form?.addEventListener('submit', async (event) => {
      event.preventDefault();
      const email = emailInput?.value.trim();
      if (!email) return;
      loginMethod = 'email';
      track('login_start', { method: 'email', location: location.pathname });
      setStatus('Enviando enlace de acceso…');
      const { error } = await supabase.auth.signInWithOtp({
        email,
        options: { emailRedirectTo: `${location.origin}/mi-biblioteca/` },
      });
      setStatus(error
        ? 'No se pudo enviar el enlace. Revisa el correo e inténtalo de nuevo.'
        : 'Te hemos enviado un enlace de acceso a tu correo. Ábrelo en este dispositivo.');
    });

    logoutBtn?.addEventListener('click', async () => {
      await supabase.auth.signOut();
      setStatus('Sesión cerrada. Tus libros siguen guardados en este navegador.');
    });
  }

  const { data: { session } } = await supabase.auth.getSession();
  await hydrateUser(session?.user || null);

  supabase.auth.onAuthStateChange((event, nextSession) => {
    if (event === 'SIGNED_IN' || event === 'SIGNED_OUT') {
      hydrateUser(nextSession?.user || null);
    }
  });
})();
