# LUMEN — Luxury Tech

Sitio de estudio de producto digital con estética Luxury Tech: fondo oscuro, luz dorada y contraste azul.

## Dirección visual

- Fondo principal `#080B14` y paneles `#101827`.
- El dorado (`#D4AF37`, `#FFD76A`) marca títulos, llamados a la acción y focos.
- El azul (`#2563EB`, `#38BDF8`) aporta profundidad en halos, bordes y estados hover.
- El espacio negativo evita que la interfaz se lea como una superficie completamente dorada o azul.

## Estructura

```text
src/
  components/
    layout/      Navbar, Footer
    sections/    Hero, Features, Projects, Contact
    ui/          Button, Logo, Reveal, SectionHeading, AmbientField
    visuals/     HeroOrbit, ProjectPreview
  data/          Contenido del sitio
  hooks/         Scroll y movimiento reducido
  lib/           Validación del formulario
```

## Desarrollo

```bash
npm install
npm run dev
```

La aplicación queda en `http://127.0.0.1:5173`.

```bash
npm run build
npm run preview
```

## Stack

React, Vite, TypeScript, Tailwind CSS, Lucide React y Framer Motion.
