export function HeroOrbit() {
  return (
    <div className="relative mx-auto aspect-square w-full max-w-[28rem]" aria-hidden="true">
      <div className="absolute inset-[8%] rounded-full bg-[radial-gradient(circle,rgba(212,175,55,0.28),transparent_62%)] blur-2xl" />
      <div className="absolute inset-[18%] rounded-full bg-[radial-gradient(circle,rgba(37,99,235,0.28),transparent_64%)] blur-xl" />

      <div className="orbit-ring orbit-spin">
        <span className="absolute left-1/2 top-0 h-2.5 w-2.5 -translate-x-1/2 -translate-y-1/2 rounded-full bg-sky shadow-[0_0_16px_rgba(56,189,248,0.9)]" />
      </div>
      <div className="orbit-ring orbit-ring-gold orbit-spin-reverse">
        <span className="absolute bottom-0 left-1/2 h-2 w-2 -translate-x-1/2 translate-y-1/2 rounded-full bg-gold-bright shadow-[0_0_14px_rgba(255,215,106,0.9)]" />
      </div>
      <div className="orbit-core" />

      <div className="glass absolute left-0 top-[18%] rounded-2xl px-3 py-2 text-xs text-mist shadow-[0_12px_30px_rgba(8,11,20,0.35)]">
        <span className="block text-[0.65rem] uppercase tracking-[0.16em] text-sky">Señal</span>
        Interfaz activa
      </div>
      <div className="glass absolute bottom-[16%] right-0 rounded-2xl px-3 py-2 text-xs text-mist shadow-[0_12px_30px_rgba(8,11,20,0.35)]">
        <span className="block text-[0.65rem] uppercase tracking-[0.16em] text-gold">Luz</span>
        Contraste medido
      </div>
    </div>
  )
}
