import { ArrowUpRight } from "lucide-react"
import { projects } from "../../data/site"
import { Reveal } from "../ui/Reveal"
import { SectionHeading } from "../ui/SectionHeading"
import { ProjectPreview } from "../visuals/ProjectPreview"

export function Projects() {
  const featured = projects.length > 3

  return (
    <section id="proyectos" className="relative z-10 scroll-mt-24 py-20 sm:py-28">
      <div className="shell">
        <Reveal>
          <SectionHeading
            kicker="Proyectos"
            title="Trabajo seleccionado, con espacio para crecer."
            description="La retícula se adapta a la cantidad de piezas. Cada tarjeta muestra una vista previa, el contexto y un camino claro hacia la conversación."
          />
        </Reveal>

        <div className="mt-12 grid gap-5 md:grid-cols-2 xl:grid-cols-3">
          {projects.map((project, index) => (
            <Reveal
              key={project.id}
              delay={index * 0.05}
              className={featured && index === 0 ? "md:col-span-2 xl:col-span-2" : undefined}
            >
              <article className="project-card flex h-full flex-col">
                <ProjectPreview kind={project.preview} title={project.title} />
                <div className="flex flex-1 flex-col p-6">
                  <p className="text-xs uppercase tracking-[0.16em] text-sky">{project.category}</p>
                  <h3 className="mt-2 font-display text-2xl font-semibold text-ink">{project.title}</h3>
                  <p className="mt-3 text-sm leading-6 text-mist">{project.summary}</p>
                  <ul className="mt-4 flex flex-wrap gap-2">
                    {project.tags.map((tag) => (
                      <li
                        key={tag}
                        className="rounded-full border border-white/8 px-2.5 py-1 text-xs text-mist"
                      >
                        {tag}
                      </li>
                    ))}
                  </ul>
                  <a
                    href="#contacto"
                    className="mt-6 inline-flex items-center gap-2 text-sm font-medium text-gold-bright transition-colors hover:text-gold"
                  >
                    Conversar sobre este tipo de proyecto
                    <ArrowUpRight size={16} aria-hidden="true" />
                  </a>
                </div>
              </article>
            </Reveal>
          ))}
        </div>
      </div>
    </section>
  )
}
