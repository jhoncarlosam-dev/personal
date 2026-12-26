import { Menu, X } from "lucide-react"
import { useEffect, useId, useState } from "react"
import { navItems } from "../../data/site"
import { useScrolled } from "../../hooks/useScrolled"
import { Button } from "../ui/Button"
import { Logo } from "../ui/Logo"

export function Navbar() {
  const scrolled = useScrolled()
  const [open, setOpen] = useState(false)
  const menuId = useId()

  useEffect(() => {
    if (!open) return

    const onKey = (event: KeyboardEvent) => {
      if (event.key === "Escape") setOpen(false)
    }

    window.addEventListener("keydown", onKey)
    return () => window.removeEventListener("keydown", onKey)
  }, [open])

  return (
    <header
      className={`fixed inset-x-0 top-0 z-50 transition-[background,box-shadow,border-color] duration-300 ${
        scrolled || open
          ? "border-b border-white/8 bg-canvas/80 shadow-[0_16px_40px_rgba(8,11,20,0.35)] backdrop-blur-xl"
          : "border-b border-transparent bg-transparent"
      }`}
    >
      <div className="shell flex h-[4.5rem] items-center justify-between gap-4">
        <Logo />

        <nav className="hidden items-center gap-8 md:flex" aria-label="Principal">
          {navItems.map((item) => (
            <a key={item.href} href={item.href} className="nav-link text-sm">
              {item.label}
            </a>
          ))}
        </nav>

        <div className="hidden md:block">
          <Button href="#contacto">Iniciar proyecto</Button>
        </div>

        <button
          type="button"
          className="grid h-11 w-11 place-items-center rounded-full border border-white/10 text-ink md:hidden"
          aria-expanded={open}
          aria-controls={menuId}
          aria-label={open ? "Cerrar menú" : "Abrir menú"}
          onClick={() => setOpen((value) => !value)}
        >
          {open ? <X size={18} /> : <Menu size={18} />}
        </button>
      </div>

      {open ? (
        <div id={menuId} className="border-t border-white/8 bg-panel px-4 py-5 md:hidden">
          <nav className="flex flex-col gap-4" aria-label="Móvil">
            {navItems.map((item) => (
              <a
                key={item.href}
                href={item.href}
                className="nav-link text-base"
                onClick={() => setOpen(false)}
              >
                {item.label}
              </a>
            ))}
            <Button href="#contacto" className="mt-2 w-full" onClick={() => setOpen(false)}>
              Iniciar proyecto
            </Button>
          </nav>
        </div>
      ) : null}
    </header>
  )
}
