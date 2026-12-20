// Alta en el boletín por correo con doble confirmación (doble opt-in) de Brevo.
// Variables de entorno en Vercel: BREVO_API_KEY, BREVO_LIST_ID y BREVO_DOI_TEMPLATE_ID
// (plantilla de confirmación con la etiqueta {{ doubleoptin }}). No guarda nada aquí ni usa cookies.
export const config = { runtime: 'edge' }

const json = (body, status = 200) => new Response(JSON.stringify(body), {
  status, headers: { 'content-type': 'application/json', 'cache-control': 'no-store' },
})

export default async function handler(request) {
  if (request.method !== 'POST') return json({ ok: false, error: 'metodo' }, 405)
  const { BREVO_API_KEY: key, BREVO_LIST_ID: list, BREVO_DOI_TEMPLATE_ID: template } = process.env
  if (!key || !list || !template) return json({ ok: false, error: 'sin_configurar' }, 503)

  let data = {}
  try { data = await request.json() } catch { return json({ ok: false, error: 'datos' }, 400) }
  // Campo trampa: los bots lo rellenan; a ellos se les responde como si todo fuera bien.
  if (data.web) return json({ ok: true })
  const email = String(data.email || '').trim().toLowerCase()
  if (email.length > 254 || !/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(email)) return json({ ok: false, error: 'email' }, 400)
  if (data.acepto !== true) return json({ ok: false, error: 'consentimiento' }, 400)
  const origen = String(data.origen || '').slice(0, 120)

  const res = await fetch('https://api.brevo.com/v3/contacts/doubleOptinConfirmation', {
    method: 'POST',
    headers: { 'api-key': key, 'content-type': 'application/json', accept: 'application/json' },
    body: JSON.stringify({
      email,
      includeListIds: [Number(list)],
      templateId: Number(template),
      redirectionUrl: 'https://labibliotecafilosofica.com/boletin/confirmado/',
      attributes: { ORIGEN: origen },
    }),
  })
  if (res.ok) return json({ ok: true })
  // Un contacto que ya existe no es un error para quien se suscribe.
  const err = await res.json().catch(() => ({}))
  if (err.code === 'duplicate_parameter') return json({ ok: true })
  return json({ ok: false, error: 'brevo' }, 502)
}
