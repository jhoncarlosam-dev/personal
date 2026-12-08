package com.scanpdf.app.domain

import java.time.LocalDateTime
import java.time.format.DateTimeFormatter
import java.util.Locale

enum class NameError {
    Empty,
    InvalidCharacters,
    TooLong,
}

sealed interface NameValidation {
    data class Valid(val fileName: String) : NameValidation
    data class Invalid(val error: NameError) : NameValidation
}

object ScanFileNames {
    const val MAX_BASE_LENGTH = 80

    private val invalidCharacters = Regex("""[\\/:*?"<>|\p{Cntrl}]""")
    private val stamp = DateTimeFormatter.ofPattern("yyyy-MM-dd_HH-mm", Locale.US)

    fun defaultBaseName(time: LocalDateTime): String = "Scan_${time.format(stamp)}"

    fun validate(raw: String): NameValidation {
        val trimmed = raw.trim()
        if (trimmed.isEmpty()) return NameValidation.Invalid(NameError.Empty)
        val base = stripPdfSuffix(trimmed).trim()
        if (base.isEmpty() || base == "." || base == "..") {
            return NameValidation.Invalid(NameError.Empty)
        }
        if (base.endsWith('.') || invalidCharacters.containsMatchIn(base)) {
            return NameValidation.Invalid(NameError.InvalidCharacters)
        }
        if (base.length > MAX_BASE_LENGTH) {
            return NameValidation.Invalid(NameError.TooLong)
        }
        return NameValidation.Valid("$base.pdf")
    }

    /**
     * Returns [fileName] when it is free. Otherwise appends " (1)", " (2)", …
     * before the extension so an existing PDF is left untouched.
     */
    fun uniqueName(fileName: String, exists: (String) -> Boolean): String {
        require(fileName.endsWith(".pdf"))
        if (!exists(fileName)) return fileName
        val base = fileName.removeSuffix(".pdf")
        for (index in 1..999) {
            val candidate = "$base ($index).pdf"
            if (!exists(candidate)) return candidate
        }
        throw IllegalStateException("Could not find a free file name")
    }

    private fun stripPdfSuffix(name: String): String {
        return if (name.endsWith(".pdf", ignoreCase = true)) name.dropLast(4) else name
    }
}
