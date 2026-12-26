import {
  Accessibility,
  Component,
  Gauge,
  Layers3,
  MousePointer2,
  Sparkles,
  type LucideIcon,
} from "lucide-react"
import { features, type FeatureIcon } from "../../data/site"
import { Reveal } from "../ui/Reveal"
import { SectionHeading } from "../ui/SectionHeading"

const icons: Record<FeatureIcon, LucideIcon> = {
  layers: Layers3,
  gauge: Gauge,
  sparkles: Sparkles,
  accessibility: Accessibility,
  component: Component,
  mouse: MousePointer2,
}

export function Features() {
  return (
    <section id="capacidades" className="relative z-10 scroll-mt-24 py-20 sm:py-28">
      <div className="shell">
        <Reveal>
          <SectionHeading
            kicker="Capacidades"
            title="Una práctica corta, con estándares altos."
            description="Seis frentes de trabajo para construir interfaces que se sienten exclusivas sin perder claridad, rendimiento ni uso real."
          />
        </Reveal>

        <div className="mt-12 grid gap-4 sm:grid-cols-2 xl:grid-cols-3">
          {features.map((feature, index) => {
            const Icon = icons[feature.icon]
            return (
              <Reveal key={feature.title} delay={index * 0.05}>
                <article className="feature-card h-full p-6">
                  <div className="relative z-10 mb-5 grid h-12 w-12 place-items-center rounded-2xl border border-gold/25 bg-gold/8 text-gold-bright">
                    <Icon size={20} aria-hidden="true" />
                  </div>
                  <h3 className="relative z-10 font-display text-xl font-semibold text-ink">
                    {feature.title}
                  </h3>
                  <p className="relative z-10 mt-3 text-sm leading-6 text-mist">{feature.description}</p>
                </article>
              </Reveal>
            )
          })}
        </div>
      </div>
    </section>
  )
}
