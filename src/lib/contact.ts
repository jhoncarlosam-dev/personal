export type ContactValues = {
  name: string
  email: string
  topic: string
  message: string
}

export type ContactErrors = Partial<Record<keyof ContactValues, string>>

const emailPattern = /^[^\s@]+@[^\s@]+\.[^\s@]+$/

export function validateContact(values: ContactValues): ContactErrors {
  const errors: ContactErrors = {}

  if (values.name.trim().length < 2) {
    errors.name = "Escribe un nombre de al menos 2 caracteres."
  }

  if (!emailPattern.test(values.email.trim())) {
    errors.email = "Usa un correo válido."
  }

  if (!values.topic) {
    errors.topic = "Elige el tipo de proyecto."
  }

  if (values.message.trim().length < 16) {
    errors.message = "Cuéntame un poco más: al menos 16 caracteres."
  }

  return errors
}
