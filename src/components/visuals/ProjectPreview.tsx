import type { ProjectPreviewKind } from "../../data/site"

type ProjectPreviewProps = {
  kind: ProjectPreviewKind
  title: string
}

export function ProjectPreview({ kind, title }: ProjectPreviewProps) {
  return (
    <div className="preview" aria-hidden="true">
      <div className="absolute inset-x-4 top-4 flex items-center justify-between text-[0.65rem] uppercase tracking-[0.16em] text-mist">
        <span>{title}</span>
        <span className="h-1.5 w-1.5 rounded-full bg-gold-bright shadow-[0_0_10px_rgba(255,215,106,0.8)]" />
      </div>
      {kind === "aurora" ? <AuroraPreview /> : null}
      {kind === "pulse" ? <PulsePreview /> : null}
      {kind === "ledger" ? <LedgerPreview /> : null}
      {kind === "atelier" ? <AtelierPreview /> : null}
      {kind === "harbor" ? <HarborPreview /> : null}
    </div>
  )
}

function AuroraPreview() {
  return (
    <div className="absolute inset-x-4 bottom-4 top-12 grid grid-cols-3 gap-2">
      <div className="col-span-2 rounded-2xl border border-white/8 bg-white/4 p-3">
        <div className="mb-3 h-2 w-16 rounded-full bg-sky/50" />
        <div className="flex h-16 items-end gap-1.5">
          {[40, 68, 52, 84, 60, 74, 46].map((height) => (
            <span
              key={height}
              className="flex-1 rounded-t-md bg-linear-to-t from-electric/40 to-sky/80"
              style={{ height: `${height}%` }}
            />
          ))}
        </div>
      </div>
      <div className="grid gap-2">
        <div className="rounded-2xl border border-gold/25 bg-gold/10 p-3">
          <div className="h-2 w-10 rounded-full bg-gold/70" />
          <div className="mt-3 h-6 w-12 rounded-md bg-gold-bright/40" />
        </div>
        <div className="rounded-2xl border border-white/8 bg-white/4 p-3">
          <div className="h-2 w-8 rounded-full bg-mist/50" />
          <div className="mt-3 h-6 w-10 rounded-md bg-sky/30" />
        </div>
      </div>
    </div>
  )
}

function PulsePreview() {
  return (
    <div className="absolute inset-x-6 bottom-5 top-12 flex items-center justify-center">
      <div className="w-full max-w-[14rem] rounded-[1.4rem] border border-white/10 bg-[#0d1524]/90 p-4 shadow-[0_16px_40px_rgba(8,11,20,0.45)]">
        <div className="mx-auto mb-3 h-1.5 w-12 rounded-full bg-white/15" />
        <div className="rounded-xl border border-sky/25 bg-electric/10 p-3">
          <div className="h-2 w-20 rounded-full bg-sky/60" />
          <div className="mt-2 h-2 w-28 rounded-full bg-white/15" />
        </div>
        <div className="mt-3 grid grid-cols-3 gap-2">
          <span className="h-8 rounded-lg bg-white/6" />
          <span className="h-8 rounded-lg bg-gold/20" />
          <span className="h-8 rounded-lg bg-white/6" />
        </div>
      </div>
    </div>
  )
}

function LedgerPreview() {
  return (
    <div className="absolute inset-x-4 bottom-4 top-12 rounded-2xl border border-white/8 bg-[#0c1422]/90 p-4">
      <div className="flex items-end justify-between">
        <div>
          <div className="h-2 w-14 rounded-full bg-mist/40" />
          <div className="mt-3 h-7 w-28 rounded-md bg-gold-bright/35" />
        </div>
        <div className="h-8 w-16 rounded-full border border-sky/30 bg-electric/15" />
      </div>
      <div className="mt-4 space-y-2">
        {[72, 54, 63].map((width) => (
          <div key={width} className="flex items-center gap-3">
            <span className="h-2 w-2 rounded-full bg-sky/70" />
            <span className="h-2 flex-1 rounded-full bg-white/8">
              <span className="block h-2 rounded-full bg-sky/40" style={{ width: `${width}%` }} />
            </span>
          </div>
        ))}
      </div>
    </div>
  )
}

function AtelierPreview() {
  return (
    <div className="absolute inset-x-4 bottom-4 top-12 grid grid-cols-3 gap-2">
      <div className="rounded-2xl bg-linear-to-br from-gold/30 to-transparent" />
      <div className="rounded-2xl bg-linear-to-b from-sky/25 to-electric/10" />
      <div className="rounded-2xl bg-linear-to-tr from-white/10 to-gold/15" />
      <div className="col-span-2 rounded-2xl border border-white/8 bg-white/4" />
      <div className="rounded-2xl border border-gold/20 bg-gold/10" />
    </div>
  )
}

function HarborPreview() {
  return (
    <div className="absolute inset-x-4 bottom-4 top-12 overflow-hidden rounded-2xl border border-white/8 bg-[#0b1320]">
      <div className="absolute left-[18%] top-[22%] h-24 w-24 rounded-full border border-sky/25" />
      <div className="absolute left-[28%] top-[34%] h-2.5 w-2.5 rounded-full bg-gold-bright shadow-[0_0_12px_rgba(255,215,106,0.8)]" />
      <div className="absolute right-4 top-4 rounded-xl border border-white/10 bg-panel/80 px-3 py-2">
        <div className="h-1.5 w-12 rounded-full bg-sky/50" />
        <div className="mt-2 h-1.5 w-16 rounded-full bg-white/15" />
      </div>
      <div className="absolute inset-x-3 bottom-3 h-10 rounded-xl border border-white/8 bg-white/4" />
    </div>
  )
}
