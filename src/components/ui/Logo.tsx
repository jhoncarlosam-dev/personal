type LogoProps = {
  compact?: boolean
}

export function Logo({ compact = false }: LogoProps) {
  return (
    <a
      href="#inicio"
      className="group inline-flex items-center gap-3 text-ink no-underline"
      aria-label="LUMEN, ir al inicio"
    >
      <span className="relative grid h-10 w-10 place-items-center rounded-2xl border border-gold/40 bg-panel shadow-[0_0_24px_rgba(212,175,55,0.18)]">
        <span className="font-display text-lg font-bold tracking-tight text-gold-bright">L</span>
        <span className="absolute -right-0.5 -top-0.5 h-2 w-2 rounded-full bg-sky shadow-[0_0_10px_rgba(56,189,248,0.8)]" />
      </span>
      {compact ? null : (
        <span className="flex flex-col leading-none">
          <span className="font-display text-sm font-bold tracking-[0.22em]">LUMEN</span>
          <span className="mt-1 text-[0.68rem] uppercase tracking-[0.16em] text-mist">
            Product studio
          </span>
        </span>
      )}
    </a>
  )
}
