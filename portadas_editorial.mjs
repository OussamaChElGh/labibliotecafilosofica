// Maqueta portadas editoriales (1200x630) y pines verticales de Pinterest (1000x1500)
// con 4 plantillas visuales distintas para evitar diseños repetitivos.
// Uso: node portadas_editorial.mjs
import { readFileSync } from 'node:fs'
import { join, resolve } from 'node:path'
import { createRequire } from 'node:module'

const { chromium } = createRequire(import.meta.url)('playwright')
const ROOT = resolve('.')
const font = (name, type) => `data:font/${type};base64,${readFileSync(join(ROOT, 'public/fonts', name)).toString('base64')}`
const imgData = rel => `data:image/jpeg;base64,${readFileSync(join(ROOT, rel)).toString('base64')}`
const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]))

const fontCss = `
@font-face{font-family:'Caslon Display';src:url('${font('libre-caslon-display.ttf', 'ttf')}')}
@font-face{font-family:Inter;src:url('${font('inter.woff2', 'woff2')}');font-weight:100 900}
@font-face{font-family:Fraunces;src:url('${font('fraunces.woff2', 'woff2')}');font-weight:100 900}
*{margin:0;box-sizing:border-box}`

const ITEMS = [
  {
    variant: 'classic-gold',
    src: 'public/editorial-images/ingles/aprender-ingles-leyendo.jpg',
    outWide: 'public/editorial-images/ingles/aprender-ingles-leyendo-portada.jpg',
    outPin: 'public/editorial-images/ingles/aprender-ingles-leyendo-pin.jpg',
    kicker: 'RUTA DE LECTURA · INGLÉS',
    title: 'Aprender inglés leyendo de A1 a C1',
    sub: 'Cuentos cortos, niveles y guías gratis en PDF y online',
    badge: 'RUTA COMPLETA',
  },
  {
    variant: 'cream-split',
    accent: '#143a2c',
    src: 'public/editorial-images/ingles/libros-por-niveles.jpg',
    outWide: 'public/editorial-images/ingles/libros-por-niveles-portada.jpg',
    outPin: 'public/editorial-images/ingles/libros-por-niveles-pin.jpg',
    kicker: 'NIVELES MCER · A1 A C1',
    title: 'Libros en inglés por niveles en PDF',
    sub: 'Qué leer en cada etapa sin frustrarte',
    badge: 'TABLA POR NIVEL',
  },
  {
    variant: 'forest-bookplate',
    accent: '#143a2c',
    src: 'public/editorial-images/ingles/lecturas-faciles-principiantes.jpg',
    outWide: 'public/editorial-images/ingles/lecturas-faciles-principiantes-portada.jpg',
    outPin: 'public/editorial-images/ingles/lecturas-faciles-principiantes-pin.jpg',
    kicker: 'NIVEL BÁSICO · A1–A2',
    title: 'Lecturas fáciles en inglés para empezar',
    sub: 'Relatos breves con glosario y lectura online gratis',
    badge: 'PRINCIPIANTES',
  },
  {
    variant: 'burgundy-editorial',
    accent: '#4a1820',
    src: 'public/editorial-images/ingles/libros-nivel-b1-b2.jpg',
    outWide: 'public/editorial-images/ingles/libros-nivel-b1-b2-portada.jpg',
    outPin: 'public/editorial-images/ingles/libros-nivel-b1-b2-pin.jpg',
    kicker: 'NIVEL INTERMEDIO · B1–B2',
    title: 'Libros en inglés nivel B1 y B2 gratis',
    sub: 'Novelas cortas y clásicos en PDF y EPUB',
    badge: 'INTERMEDIO',
  },
  {
    variant: 'forest-bookplate',
    accent: '#16233b',
    src: 'public/editorial-images/ingles/cuentos-traduccion-vocabulario.jpg',
    outWide: 'public/editorial-images/ingles/cuentos-traduccion-vocabulario-portada.jpg',
    outPin: 'public/editorial-images/ingles/cuentos-traduccion-vocabulario-pin.jpg',
    kicker: 'MÉTODO BILINGÜE',
    title: 'Cuentos cortos en inglés con vocabulario',
    sub: 'Resumen en español + texto original paso a paso',
    badge: 'CON GLOSARIO',
  },
  {
    variant: 'cream-split',
    accent: '#4f3615',
    src: 'public/editorial-images/ingles/mejorar-reading-ingles.jpg',
    outWide: 'public/editorial-images/ingles/mejorar-reading-ingles-portada.jpg',
    outPin: 'public/editorial-images/ingles/mejorar-reading-ingles-pin.jpg',
    kicker: 'CAMBRIDGE · EOI · READING',
    title: 'Cómo mejorar el Reading leyendo libros',
    sub: 'Técnicas prácticas de lectura extensiva e intensiva',
    badge: 'EXÁMENES B1–C1',
  },
]

function wideHtml(item, dataUri) {
  if (item.variant === 'cream-split') {
    return `<!doctype html><meta charset="utf-8"><style>${fontCss}
html,body{width:1200px;height:630px;overflow:hidden}
body{display:grid;grid-template-columns:1.15fr .85fr;background:#f7f4ee;color:#161015;font-family:Inter,sans-serif}
.text{padding:48px 54px;display:flex;flex-direction:column;justify-content:space-between;border-right:1px solid #d8d3ca}
.top{display:flex;align-items:center;justify-content:space-between;gap:12px}
.brand{font-size:12px;letter-spacing:3.5px;font-weight:700;color:#6b6360}
.pill{background:${item.accent};color:#f7f4ee;font-size:11px;letter-spacing:2px;font-weight:600;padding:7px 14px;border-radius:999px}
.kicker{color:${item.accent};font-size:13px;letter-spacing:3.5px;font-weight:700;margin-bottom:14px}
h1{font-family:'Caslon Display',Fraunces,serif;font-weight:400;font-size:56px;line-height:1.05;color:#161015}
.sub{margin-top:16px;font-size:21px;line-height:1.4;color:#4a433f}
.foot{font-size:13px;font-weight:600;color:${item.accent};letter-spacing:1.5px;text-transform:uppercase}
.photo{position:relative;overflow:hidden}
.photo img{width:100%;height:100%;object-fit:cover;display:block}
</style>
<div class="text">
  <div class="top"><span class="brand">LA BIBLIOTECA FILOSÓFICA</span><span class="pill">${esc(item.badge)}</span></div>
  <div><div class="kicker">${esc(item.kicker)}</div><h1>${esc(item.title)}</h1><p class="sub">${esc(item.sub)}</p></div>
  <div class="foot">Lectura online · PDF y EPUB gratis ↗</div>
</div>
<div class="photo"><img src="${dataUri}"></div>`
  }

  if (item.variant === 'forest-bookplate') {
    return `<!doctype html><meta charset="utf-8"><style>${fontCss}
html,body{width:1200px;height:630px;overflow:hidden}
body{background:${item.accent};color:#f7f4ee;font-family:Inter,sans-serif;display:grid;grid-template-columns:.92fr 1.08fr;gap:48px;padding:44px 56px;align-items:center;position:relative}
body::after{content:"";position:absolute;inset:18px;border:1px solid #c8a96a66;pointer-events:none}
.frame{height:510px;border-radius:14px;overflow:hidden;border:2px solid #c8a96a99;box-shadow:0 24px 50px #0006}
.frame img{width:100%;height:100%;object-fit:cover;display:block}
.text{display:flex;flex-direction:column;gap:18px}
.brand{font-size:12px;letter-spacing:4px;font-weight:600;color:#f7f4eeb3}
.kicker{color:#c8a96a;font-size:14px;letter-spacing:3.5px;font-weight:600}
h1{font-family:'Caslon Display',Fraunces,serif;font-weight:400;font-size:56px;line-height:1.05}
.sub{font-size:21px;line-height:1.42;color:#f7f4eedd}
.cta{align-self:flex-start;margin-top:8px;background:#c8a96a;color:#17130d;font-size:14px;font-weight:700;padding:11px 22px;border-radius:999px;letter-spacing:.8px}
</style>
<div class="frame"><img src="${dataUri}"></div>
<div class="text">
  <div class="brand">LA BIBLIOTECA FILOSÓFICA</div>
  <div class="kicker">${esc(item.kicker)}</div>
  <h1>${esc(item.title)}</h1>
  <p class="sub">${esc(item.sub)}</p>
  <span class="cta">${esc(item.badge)} · PDF Y ONLINE ↗</span>
</div>`
  }

  if (item.variant === 'burgundy-editorial') {
    return `<!doctype html><meta charset="utf-8"><style>${fontCss}
html,body{width:1200px;height:630px;overflow:hidden}
body{position:relative;font-family:Inter,sans-serif;color:#f7f4ee;background:#161015;display:flex;align-items:center;padding:52px 64px}
.bg{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.scrim{position:absolute;inset:0;background:linear-gradient(90deg,rgba(74,24,32,.95) 0%,rgba(44,14,20,.82) 48%,rgba(14,12,10,.20) 100%)}
.box{position:relative;max-width:660px;display:flex;flex-direction:column;gap:16px}
.pill{align-self:flex-start;border:1px solid #c8a96a;color:#c8a96a;font-size:12px;letter-spacing:3px;font-weight:600;padding:7px 14px;border-radius:999px}
h1{font-family:'Caslon Display',Fraunces,serif;font-weight:400;font-size:60px;line-height:1.04}
.sub{font-size:22px;line-height:1.4;color:#f7f4eedd}
.brand{margin-top:10px;font-size:12px;letter-spacing:4px;color:#f7f4eeaa}
</style>
<img class="bg" src="${dataUri}">
<div class="scrim"></div>
<div class="box">
  <span class="pill">${esc(item.kicker)}</span>
  <h1>${esc(item.title)}</h1>
  <p class="sub">${esc(item.sub)}</p>
  <span class="brand">LA BIBLIOTECA FILOSÓFICA · ${esc(item.badge)}</span>
</div>`
  }

  return `<!doctype html><meta charset="utf-8"><style>${fontCss}
html,body{width:1200px;height:630px;overflow:hidden}
body{position:relative;font-family:Inter,sans-serif;color:#f7f4ee;background:#14110e;display:flex;align-items:flex-end;padding:56px 72px}
.bg{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.scrim{position:absolute;inset:0;background:linear-gradient(180deg,rgba(14,12,10,.15) 0%,rgba(14,12,10,.55) 45%,rgba(14,12,10,.90) 100%),linear-gradient(90deg,rgba(14,12,10,.72) 0%,rgba(14,12,10,.18) 70%)}
.frame{position:absolute;inset:22px;border:1.5px solid #c8a96a99;pointer-events:none}
.box{position:relative;max-width:920px;display:flex;flex-direction:column;gap:14px}
.top{display:flex;justify-content:space-between;align-items:center;position:fixed;top:44px;left:56px;right:56px}
.brand{font-size:13px;letter-spacing:4px;font-weight:600;color:#f7f4eecc}
.pill{background:#143a2cee;border:1px solid #c8a96a;color:#f7f4ee;font-size:12px;letter-spacing:2.5px;font-weight:600;padding:8px 16px;border-radius:999px}
.kicker{color:#c8a96a;font-size:15px;letter-spacing:4px;font-weight:600}
h1{font-family:'Caslon Display',Fraunces,serif;font-weight:400;font-size:66px;line-height:1.04;text-shadow:0 4px 24px rgba(0,0,0,.5)}
.sub{font-size:23px;line-height:1.35;color:#f7f4eedd;max-width:760px}
</style>
<img class="bg" src="${dataUri}">
<div class="scrim"></div>
<div class="frame"></div>
<div class="top"><span class="brand">LA BIBLIOTECA FILOSÓFICA</span><span class="pill">${esc(item.badge)}</span></div>
<div class="box">
  <div class="kicker">${esc(item.kicker)}</div>
  <h1>${esc(item.title)}</h1>
  <p class="sub">${esc(item.sub)}</p>
</div>`
}

function pinHtml(item, dataUri) {
  if (item.variant === 'cream-split') {
    return `<!doctype html><meta charset="utf-8"><style>${fontCss}
html,body{width:1000px;height:1500px;overflow:hidden}
body{display:grid;grid-template-rows:800px 1fr;background:#f7f4ee;color:#161015;font-family:Inter,sans-serif}
.photo{position:relative;overflow:hidden}
.photo img{width:100%;height:100%;object-fit:cover;display:block}
.badge{position:absolute;top:36px;left:40px;background:${item.accent};color:#f7f4ee;font-size:14px;letter-spacing:2.5px;font-weight:700;padding:11px 22px;border-radius:999px}
.panel{padding:52px 64px 56px;display:flex;flex-direction:column;justify-content:space-between;border-top:4px solid #c8a96a}
.kicker{color:${item.accent};font-size:17px;letter-spacing:4px;font-weight:700;margin-bottom:16px}
h1{font-family:'Caslon Display',Fraunces,serif;font-weight:400;font-size:74px;line-height:1.04;color:#161015}
.sub{margin-top:18px;font-size:27px;line-height:1.38;color:#4a433f}
.foot{display:flex;justify-content:space-between;align-items:center;padding-top:24px;border-top:1px solid #d8d3ca}
.brand{font-size:14px;letter-spacing:3.5px;font-weight:700;color:#6b6360}
.cta{background:${item.accent};color:#f7f4ee;font-size:19px;font-weight:600;padding:15px 28px;border-radius:999px}
</style>
<div class="photo"><img src="${dataUri}"><span class="badge">${esc(item.badge)}</span></div>
<div class="panel">
  <div><div class="kicker">${esc(item.kicker)}</div><h1>${esc(item.title)}</h1><p class="sub">${esc(item.sub)}</p></div>
  <div class="foot"><span class="brand">LA BIBLIOTECA FILOSÓFICA</span><span class="cta">Ver guía gratis ↗</span></div>
</div>`
  }

  if (item.variant === 'forest-bookplate') {
    return `<!doctype html><meta charset="utf-8"><style>${fontCss}
html,body{width:1000px;height:1500px;overflow:hidden}
body{background:${item.accent};color:#f7f4ee;font-family:Inter,sans-serif;display:flex;flex-direction:column;justify-content:space-between;padding:56px 64px;position:relative}
body::after{content:"";position:absolute;inset:24px;border:1.5px solid #c8a96a88;pointer-events:none}
.head{display:flex;justify-content:space-between;align-items:center}
.brand{font-size:15px;letter-spacing:4px;font-weight:600;color:#f7f4eecc}
.tag{border:1px solid #c8a96a;color:#c8a96a;font-size:13px;letter-spacing:2.5px;font-weight:600;padding:9px 18px;border-radius:999px}
.title-box{text-align:center;padding:8px 12px}
.kicker{color:#c8a96a;font-size:17px;letter-spacing:4px;font-weight:600;margin-bottom:14px}
h1{font-family:'Caslon Display',Fraunces,serif;font-weight:400;font-size:74px;line-height:1.04}
.frame{height:670px;border-radius:18px;overflow:hidden;border:2px solid #c8a96aaa;box-shadow:0 26px 56px #0006}
.frame img{width:100%;height:100%;object-fit:cover;display:block}
.foot{display:flex;justify-content:space-between;align-items:center;gap:20px}
.sub{font-size:24px;line-height:1.35;color:#f7f4eedd;max-width:620px}
.cta{background:#c8a96a;color:#17130d;font-size:19px;font-weight:700;padding:15px 28px;border-radius:999px;white-space:nowrap}
</style>
<div class="head"><span class="brand">LA BIBLIOTECA FILOSÓFICA</span><span class="tag">${esc(item.badge)}</span></div>
<div class="title-box"><div class="kicker">${esc(item.kicker)}</div><h1>${esc(item.title)}</h1></div>
<div class="frame"><img src="${dataUri}"></div>
<div class="foot"><p class="sub">${esc(item.sub)}</p><span class="cta">Leer ↗</span></div>`
  }

  if (item.variant === 'burgundy-editorial') {
    return `<!doctype html><meta charset="utf-8"><style>${fontCss}
html,body{width:1000px;height:1500px;overflow:hidden}
body{position:relative;font-family:Inter,sans-serif;color:#f7f4ee;background:#161015;display:flex;flex-direction:column;justify-content:flex-end;padding:64px}
.bg{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.scrim{position:absolute;inset:0;background:linear-gradient(180deg,rgba(22,16,21,.25) 0%,rgba(74,24,32,.78) 52%,rgba(44,12,18,.97) 100%)}
.card{position:relative;background:rgba(22,16,21,.72);backdrop-filter:blur(8px);border:1.5px solid #c8a96a88;border-radius:20px;padding:48px 50px;display:flex;flex-direction:column;gap:20px}
.top{display:flex;justify-content:space-between;align-items:center}
.kicker{color:#c8a96a;font-size:16px;letter-spacing:3.5px;font-weight:600}
.brand{font-size:13px;letter-spacing:3px;color:#f7f4eeaa}
h1{font-family:'Caslon Display',Fraunces,serif;font-weight:400;font-size:74px;line-height:1.03}
.sub{font-size:27px;line-height:1.38;color:#f7f4eedd}
.cta{align-self:flex-start;margin-top:6px;background:#c8a96a;color:#17130d;font-size:20px;font-weight:700;padding:15px 30px;border-radius:999px}
</style>
<img class="bg" src="${dataUri}">
<div class="scrim"></div>
<div class="card">
  <div class="top"><span class="kicker">${esc(item.kicker)}</span><span class="brand">LA BIBLIOTECA FILOSÓFICA</span></div>
  <h1>${esc(item.title)}</h1>
  <p class="sub">${esc(item.sub)}</p>
  <span class="cta">Descargar y leer gratis ↗</span>
</div>`
  }

  return `<!doctype html><meta charset="utf-8"><style>${fontCss}
html,body{width:1000px;height:1500px;overflow:hidden}
body{position:relative;font-family:Inter,sans-serif;color:#f7f4ee;background:#14110e;display:flex;flex-direction:column;justify-content:space-between;padding:72px 68px}
.bg{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.scrim{position:absolute;inset:0;background:linear-gradient(180deg,rgba(14,12,10,.78) 0%,rgba(14,12,10,.18) 38%,rgba(14,12,10,.45) 62%,rgba(14,12,10,.94) 100%)}
.frame{position:absolute;inset:28px;border:2px solid #c8a96a99;pointer-events:none}
.head{position:relative;display:flex;justify-content:space-between;align-items:center}
.brand{font-size:16px;letter-spacing:4.5px;font-weight:600;color:#f7f4eedd}
.tag{background:#143a2cee;border:1px solid #c8a96a;color:#f7f4ee;font-size:13px;letter-spacing:2.5px;font-weight:600;padding:10px 18px;border-radius:999px}
.foot{position:relative;display:flex;flex-direction:column;gap:22px}
.kicker{color:#c8a96a;font-size:18px;letter-spacing:4.5px;font-weight:600}
h1{font-family:'Caslon Display',Fraunces,serif;font-weight:400;font-size:84px;line-height:1.02;text-shadow:0 6px 28px rgba(0,0,0,.6)}
.sub{font-size:29px;line-height:1.38;color:#f7f4eedd}
.cta{align-self:flex-start;margin-top:8px;background:#c8a96a;color:#17130d;font-size:20px;font-weight:700;padding:16px 32px;border-radius:999px;letter-spacing:.5px}
</style>
<img class="bg" src="${dataUri}">
<div class="scrim"></div>
<div class="frame"></div>
<div class="head"><span class="brand">LA BIBLIOTECA FILOSÓFICA</span><span class="tag">${esc(item.badge)}</span></div>
<div class="foot">
  <div class="kicker">${esc(item.kicker)}</div>
  <h1>${esc(item.title)}</h1>
  <p class="sub">${esc(item.sub)}</p>
  <span class="cta">Leer guía completa ↗</span>
</div>`
}

const browser = await chromium.launch({ channel: process.env.NAVEGADOR || 'msedge' })
const page = await browser.newPage()

for (const item of ITEMS) {
  const dataUri = imgData(item.src)
  await page.setViewportSize({ width: 1200, height: 630 })
  await page.setContent(wideHtml(item, dataUri), { waitUntil: 'load' })
  await page.screenshot({ path: join(ROOT, item.outWide), type: 'jpeg', quality: 90 })

  await page.setViewportSize({ width: 1000, height: 1500 })
  await page.setContent(pinHtml(item, dataUri), { waitUntil: 'load' })
  await page.screenshot({ path: join(ROOT, item.outPin), type: 'jpeg', quality: 90 })
  console.log(`OK ${item.outWide} + ${item.outPin}`)
}

await browser.close()
