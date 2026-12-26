import { navItems } from "../../data/site"
import { Logo } from "../ui/Logo"

export function Footer() {
  return (
    <footer className="relative z-10 border-t border-white/8">
      <div className="pointer-events-none absolute inset-x-0 top-0 h-px bg-linear-to-r from-transparent via-gold/50 to-transparent" />
      <div className="shell flex flex-col gap-8 py-10 md:flex-row md:items-end md:justify-between">
        <div>
          <Logo />
          <p className="mt-4 max-w-sm text-sm leading-6 text-mist">
            Estudio de desarrollo y diseño de interfaz. Productos con presencia, precisión y luz
            contenida.
          </p>
        </div>

        <nav aria-label="Pie de página" className="flex flex-wrap gap-x-6 gap-y-3">
          {navItems.map((item) => (
            <a key={item.href} href={item.href} className="nav-link text-sm">
              {item.label}
            </a>
          ))}
        </nav>
      </div>
      <div className="shell flex flex-col gap-2 border-t border-white/6 py-5 text-sm text-mist sm:flex-row sm:items-center sm:justify-between">
        <p>© 2026 LUMEN. Todos los derechos reservados.</p>
        <p className="text-gold/80">Luz dorada, contraste azul, fondo profundo.</p>
      </div>
    </footer>
  )
}
