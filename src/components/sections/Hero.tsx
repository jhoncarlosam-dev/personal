import { ArrowRight } from "lucide-react"
import { Button } from "../ui/Button"
import { Reveal } from "../ui/Reveal"
import { HeroOrbit } from "../visuals/HeroOrbit"

export function Hero() {
  return (
    <section id="inicio" className="relative z-10 scroll-mt-24 overflow-hidden pt-28 sm:pt-32">
      <div className="pointer-events-none absolute inset-0 bg-[radial-gradient(circle_at_18%_20%,rgba(212,175,55,0.14),transparent_34%),radial-gradient(circle_at_82%_18%,rgba(37,99,235,0.18),transparent_32%)]" />
      <div className="shell relative grid items-center gap-12 pb-20 lg:grid-cols-[1.05fr_0.95fr] lg:gap-8 lg:pb-28">
        <Reveal>
          <p className="section-kicker">Estudio de producto digital</p>
          <h1 className="mt-5 max-w-xl font-display text-5xl font-semibold leading-[0.95] tracking-tight text-ink sm:text-6xl lg:text-7xl">
            Interfaces que imponen <span className="gold-sheen">presencia</span>.
          </h1>
          <p className="mt-6 max-w-xl text-lg leading-8 text-mist">
            Diseño y desarrollo productos con una dirección visual precisa: profundidad oscura, luz
            dorada y contraste azul. Cada pantalla se construye para transmitir dominio técnico y
            calma.
          </p>
          <div className="mt-8 flex flex-col gap-3 sm:flex-row">
            <Button href="#proyectos">
              Explorar proyectos
              <ArrowRight size={16} />
            </Button>
            <Button href="#contacto" variant="blue">
              Conversar
            </Button>
          </div>
          <dl className="mt-10 grid max-w-lg grid-cols-3 gap-4 border-t border-white/8 pt-6">
            <div>
              <dt className="text-xs uppercase tracking-[0.16em] text-mist">Enfoque</dt>
              <dd className="mt-1 font-display text-lg text-ink">Producto</dd>
            </div>
            <div>
              <dt className="text-xs uppercase tracking-[0.16em] text-mist">Materia</dt>
              <dd className="mt-1 font-display text-lg text-gold-bright">Interfaz</dd>
            </div>
            <div>
              <dt className="text-xs uppercase tracking-[0.16em] text-mist">Ritmo</dt>
              <dd className="mt-1 font-display text-lg text-sky">Precisión</dd>
            </div>
          </dl>
        </Reveal>

        <Reveal delay={0.12} className="relative">
          <HeroOrbit />
        </Reveal>
      </div>
    </section>
  )
}
