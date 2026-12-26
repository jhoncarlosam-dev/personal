type SectionHeadingProps = {
  kicker: string
  title: string
  description: string
  align?: "left" | "center"
}

export function SectionHeading({
  kicker,
  title,
  description,
  align = "left",
}: SectionHeadingProps) {
  const alignment = align === "center" ? "mx-auto max-w-2xl text-center" : "max-w-2xl"

  return (
    <div className={alignment}>
      <p className={`section-kicker ${align === "center" ? "justify-center" : ""}`}>{kicker}</p>
      <h2 className="mt-4 font-display text-3xl font-semibold tracking-tight text-ink sm:text-4xl">
        {title}
      </h2>
      <p className="mt-4 text-base leading-7 text-mist sm:text-lg">{description}</p>
    </div>
  )
}
