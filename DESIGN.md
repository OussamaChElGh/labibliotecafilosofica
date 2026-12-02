# DESIGN.md — La Biblioteca Filosófica

Sistema visual editorial para **La Biblioteca Filosófica**: lectura clásica, catálogo de obras de dominio público, rutas guiadas y estantería personal (`Mi biblioteca`).

## 1. Paleta de color y superficies

| Token CSS | Valor | Uso | Contraste |
|---|---|---|---|
| `--forest-deep` | `#083024` | Cabecera (`masthead`), hero, cabeceras interiores, sala de lectura y pie (`footer`) | Fondo oscuro principal |
| `--forest` | `#064c37` | Botones primarios, estados activos, acentos de marca | > 8:1 con `--paper` |
| `--paper` | `#f7f4ee` | Lienzo principal de página y texto principal sobre `--forest-deep` | > 13:1 con `--ink` / `--forest-deep` |
| `--paper-warm` | `#faf8f3` | Superficie de tarjetas del catálogo y fichas | > 13:1 con `--ink` |
| `--paper-muted` | `#d6e6de` | Texto secundario, subtítulos y kickers sobre `--forest-deep` (tinte verde claro de la misma familia) | > 11:1 sobre `#083024` |
| `--ink` | `#161015` | Texto principal y encabezados sobre superficies claras | > 15:1 sobre `#f7f4ee` |
| `--muted` | `#4a4348` | Metadatos y texto secundario sobre superficies claras | > 7.5:1 sobre `#f7f4ee` |
| `--rule` | `#d8d3ca` | Divisores y bordes sutiles sobre papel | — |
| `--gold` | `#c9a75d` | Detalles de lomo, sellos de lectura y acentos editoriales | — |
| `--storybook-sky` | `#43a1d7` | Anillo de foco (`:focus-visible`) y barra de progreso de lectura | — |

**Regla de contraste:** Nunca usar grises neutros (`#aaa`, `#bbb`, `#b5afa5`) sobre `#083024`; usar `--paper-muted` (`#ded9cf`) o `--paper` (`#f7f4ee`).

## 2. Tipografía

- **Display / Títulos:** `'Caslon Display', Georgia, serif` (`--display`, `--folio-serif`)
- **UI / Cuerpo:** `'Inter', ui-sans-serif, system-ui, -apple-system, sans-serif` (`--font-inter`)
- **Pisos de legibilidad:**
  - Texto funcional de UI (botones, enlaces, navegación, etiquetas, metadatos, kickers): **`>= 11px`** (recomendado `12px–13px`).
  - Cuerpo de texto y lectura: **`>= 14px`** (ideal `16px–18px` en lectura).

## 3. Espaciado, tarjetas y objetivos táctiles

- **Tarjetas:** Toda tarjeta con borde o fondo debe mantener `padding >= 16px` y evitar que sus hijos queden pegados al borde (`cramped-padding`).
- **Objetivos táctiles:** Botones, píldoras de filtro, controles de limpieza (`search-clear`) y enlaces de acción en móvil deben tener **`min-height: 44px`** (y `min-width: 44px` en botones de icono).
- **Breakpoints estándar:** `640px` (móvil compacto), `768px` (tablet / navegación móvil), `1024px` (escritorio medio).

## 4. Movimiento y accesibilidad

- `prefers-reduced-motion: reduce`: desactivar transformaciones espaciales y `scroll-behavior`, manteniendo transiciones breves (`0.12s`) de color/opacidad para feedback de estado y foco.
- Todos los flujos interactivos (como mover libros entre baldas en `Mi biblioteca`) deben ser operables mediante clic/teclado y toque, nunca exclusivamente con arrastrar y soltar de ratón.
