export const navItems = [
  { href: "#inicio", label: "Inicio" },
  { href: "#capacidades", label: "Capacidades" },
  { href: "#proyectos", label: "Proyectos" },
  { href: "#contacto", label: "Contacto" },
] as const

export const features = [
  {
    title: "Arquitectura de interfaz",
    description:
      "Componentes reutilizables, estados claros y una base que crece sin perder el carácter del producto.",
    icon: "layers",
  },
  {
    title: "Rendimiento medible",
    description:
      "Carga ligera, movimiento contenido y una lectura fluida en teléfono, tableta y escritorio.",
    icon: "gauge",
  },
  {
    title: "Dirección visual",
    description:
      "Jerarquía, espacio y luz usados para guiar la atención. El oro destaca; el azul da profundidad.",
    icon: "sparkles",
  },
  {
    title: "Accesibilidad real",
    description:
      "Contraste, teclado, semántica y foco visible forman parte del diseño desde el primer trazo.",
    icon: "accessibility",
  },
  {
    title: "Sistemas coherentes",
    description:
      "Tokens, tipografía y patrones que sostienen la identidad en cada sección y en cada estado.",
    icon: "component",
  },
  {
    title: "Detalle de interacción",
    description:
      "Hover, foco y transiciones con intención, siempre al servicio de la lectura y no del espectáculo.",
    icon: "mouse",
  },
] as const

export type FeatureIcon = (typeof features)[number]["icon"]

export type ProjectPreviewKind = "aurora" | "ledger" | "atelier" | "pulse" | "harbor"

export type Project = {
  id: string
  title: string
  category: string
  summary: string
  tags: string[]
  preview: ProjectPreviewKind
}

export const projects: Project[] = [
  {
    id: "nebula",
    title: "Nébula",
    category: "Panel de operaciones",
    summary:
      "Una sala de control para leer el estado de un sistema en segundos, con métricas quietas y alertas precisas.",
    tags: ["Dashboard", "Datos", "Tiempo real"],
    preview: "aurora",
  },
  {
    id: "vesper",
    title: "Vesper",
    category: "Reserva privada",
    summary:
      "Un flujo de reservas con ritmo lento, confirmaciones claras y una atmósfera de servicio discreto.",
    tags: ["Producto", "Flujos", "Lujo"],
    preview: "pulse",
  },
  {
    id: "helios",
    title: "Helios",
    category: "Mesa financiera",
    summary:
      "Lectura de portafolio con números grandes, contraste alto y el mínimo ruido visual posible.",
    tags: ["Fintech", "Tipografía", "Claridad"],
    preview: "ledger",
  },
  {
    id: "atelier",
    title: "Atelier",
    category: "Archivo creativo",
    summary:
      "Una galería editorial para estudios que venden criterio. El contenido manda; la interfaz acompaña.",
    tags: ["Editorial", "Galería", "Marca"],
    preview: "atelier",
  },
  {
    id: "harbor",
    title: "Harbor",
    category: "Movilidad urbana",
    summary:
      "Mapa, trayecto y estados de viaje con una jerarquía nocturna pensada para usarse en movimiento.",
    tags: ["Mapas", "Móvil", "Estados"],
    preview: "harbor",
  },
]

export const contactTopics = [
  "Sitio de producto",
  "Sistema de interfaz",
  "Rediseño visual",
  "Colaboración técnica",
] as const
