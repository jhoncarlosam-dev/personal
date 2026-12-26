import { Footer } from "./components/layout/Footer"
import { Navbar } from "./components/layout/Navbar"
import { Contact } from "./components/sections/Contact"
import { Features } from "./components/sections/Features"
import { Hero } from "./components/sections/Hero"
import { Projects } from "./components/sections/Projects"
import { AmbientField } from "./components/ui/AmbientField"

export default function App() {
  return (
    <div className="relative min-h-screen bg-canvas text-ink">
      <a href="#contenido" className="skip-link">
        Saltar al contenido
      </a>
      <AmbientField />
      <Navbar />
      <main id="contenido">
        <Hero />
        <Features />
        <Projects />
        <Contact />
      </main>
      <Footer />
    </div>
  )
}
