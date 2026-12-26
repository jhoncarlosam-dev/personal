import { useId, useState, type FormEvent } from "react"
import { contactTopics } from "../../data/site"
import { validateContact, type ContactErrors, type ContactValues } from "../../lib/contact"
import { Button } from "../ui/Button"
import { Reveal } from "../ui/Reveal"
import { SectionHeading } from "../ui/SectionHeading"

const initialValues: ContactValues = {
  name: "",
  email: "",
  topic: "",
  message: "",
}

export function Contact() {
  const formId = useId()
  const [values, setValues] = useState<ContactValues>(initialValues)
  const [errors, setErrors] = useState<ContactErrors>({})
  const [submitted, setSubmitted] = useState(false)

  const update = (field: keyof ContactValues, value: string) => {
    setValues((current) => ({ ...current, [field]: value }))
    setSubmitted(false)
  }

  const onSubmit = (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault()
    const nextErrors = validateContact(values)
    setErrors(nextErrors)

    if (Object.keys(nextErrors).length > 0) {
      setSubmitted(false)
      return
    }

    setSubmitted(true)
    setValues(initialValues)
  }

  return (
    <section id="contacto" className="relative z-10 scroll-mt-24 py-20 sm:py-28">
      <div className="shell grid gap-10 lg:grid-cols-[0.9fr_1.1fr] lg:items-start">
        <Reveal>
          <SectionHeading
            kicker="Contacto"
            title="Cuéntame el proyecto con calma."
            description="Un formulario directo, con campos oscuros y foco dorado. La validación ocurre en el navegador antes de confirmar el mensaje."
          />
          <div className="mt-8 rounded-3xl border border-white/8 bg-panel/70 p-5">
            <p className="text-sm leading-6 text-mist">
              Esta demostración no envía datos a un servidor. Si el formulario es válido, confirma
              que el mensaje quedó preparado en esta sesión.
            </p>
          </div>
        </Reveal>

        <Reveal delay={0.08}>
          <form
            className="glass rounded-[1.8rem] p-6 shadow-[0_20px_50px_rgba(8,11,20,0.35)] sm:p-8"
            onSubmit={onSubmit}
            noValidate
          >
            <div className="grid gap-5 sm:grid-cols-2">
              <Field
                id={`${formId}-name`}
                label="Nombre"
                error={errors.name}
                value={values.name}
                onChange={(value) => update("name", value)}
                autoComplete="name"
              />
              <Field
                id={`${formId}-email`}
                label="Correo"
                type="email"
                error={errors.email}
                value={values.email}
                onChange={(value) => update("email", value)}
                autoComplete="email"
              />
            </div>

            <div className="mt-5">
              <label htmlFor={`${formId}-topic`} className="mb-2 block text-sm text-ink">
                Tipo de proyecto
              </label>
              <select
                id={`${formId}-topic`}
                className="field"
                value={values.topic}
                aria-invalid={Boolean(errors.topic)}
                aria-describedby={errors.topic ? `${formId}-topic-error` : undefined}
                onChange={(event) => update("topic", event.target.value)}
              >
                <option value="">Selecciona una opción</option>
                {contactTopics.map((topic) => (
                  <option key={topic} value={topic}>
                    {topic}
                  </option>
                ))}
              </select>
              {errors.topic ? (
                <p id={`${formId}-topic-error`} className="mt-2 text-sm text-red-200" role="alert">
                  {errors.topic}
                </p>
              ) : null}
            </div>

            <div className="mt-5">
              <label htmlFor={`${formId}-message`} className="mb-2 block text-sm text-ink">
                Mensaje
              </label>
              <textarea
                id={`${formId}-message`}
                className="field min-h-36 resize-y"
                value={values.message}
                aria-invalid={Boolean(errors.message)}
                aria-describedby={errors.message ? `${formId}-message-error` : undefined}
                onChange={(event) => update("message", event.target.value)}
              />
              {errors.message ? (
                <p id={`${formId}-message-error`} className="mt-2 text-sm text-red-200" role="alert">
                  {errors.message}
                </p>
              ) : null}
            </div>

            <div className="mt-6 flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
              <Button type="submit">Enviar mensaje</Button>
              {submitted ? (
                <p className="text-sm text-gold-bright" role="status">
                  Mensaje validado. Quedó listo en esta demostración.
                </p>
              ) : null}
            </div>
          </form>
        </Reveal>
      </div>
    </section>
  )
}

type FieldProps = {
  id: string
  label: string
  value: string
  error?: string
  type?: string
  autoComplete?: string
  onChange: (value: string) => void
}

function Field({ id, label, value, error, type = "text", autoComplete, onChange }: FieldProps) {
  return (
    <div>
      <label htmlFor={id} className="mb-2 block text-sm text-ink">
        {label}
      </label>
      <input
        id={id}
        type={type}
        className="field"
        value={value}
        autoComplete={autoComplete}
        aria-invalid={Boolean(error)}
        aria-describedby={error ? `${id}-error` : undefined}
        onChange={(event) => onChange(event.target.value)}
      />
      {error ? (
        <p id={`${id}-error`} className="mt-2 text-sm text-red-200" role="alert">
          {error}
        </p>
      ) : null}
    </div>
  )
}
