package com.scanpdf.app.domain

import java.time.LocalDateTime
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test

class ScanFileNamesTest {
    @Test
    fun defaultName_usesDateAndMinute() {
        val name = ScanFileNames.defaultBaseName(LocalDateTime.of(2026, 12, 8, 14, 5))
        assertEquals("Scan_2026-12-08_14-05", name)
    }

    @Test
    fun validate_addsPdfSuffixOnce() {
        val validation = ScanFileNames.validate("  Report.PDF  ")
        assertEquals(NameValidation.Valid("Report.pdf"), validation)
    }

    @Test
    fun validate_rejectsEmptyAndSuffixOnly() {
        assertEquals(NameValidation.Invalid(NameError.Empty), ScanFileNames.validate("   "))
        assertEquals(NameValidation.Invalid(NameError.Empty), ScanFileNames.validate(".pdf"))
    }

    @Test
    fun validate_rejectsInvalidCharacters() {
        val blocked = listOf("\\", "/", ":", "*", "?", "\"", "<", ">", "|", "a\nb")
        blocked.forEach { character ->
            val validation = ScanFileNames.validate("Scan$character")
            assertEquals(character, NameValidation.Invalid(NameError.InvalidCharacters), validation)
        }
    }

    @Test
    fun validate_rejectsTrailingDotAndTooLongNames() {
        assertEquals(
            NameValidation.Invalid(NameError.InvalidCharacters),
            ScanFileNames.validate("Report."),
        )
        val tooLong = "a".repeat(ScanFileNames.MAX_BASE_LENGTH + 1)
        assertEquals(NameValidation.Invalid(NameError.TooLong), ScanFileNames.validate(tooLong))
        assertTrue(ScanFileNames.validate("a".repeat(ScanFileNames.MAX_BASE_LENGTH)) is NameValidation.Valid)
    }

    @Test
    fun uniqueName_appendsParenthesesBeforeExtension() {
        val taken = setOf("Scan_2026-12-08_14-05.pdf", "Scan_2026-12-08_14-05 (1).pdf")
        val unique = ScanFileNames.uniqueName("Scan_2026-12-08_14-05.pdf") { it in taken }
        assertEquals("Scan_2026-12-08_14-05 (2).pdf", unique)
    }

    @Test
    fun uniqueName_keepsTheOriginalWhenItIsFree() {
        val unique = ScanFileNames.uniqueName("Notes.pdf") { false }
        assertEquals("Notes.pdf", unique)
    }

    @Test
    fun compressionLimits_matchTheProductRequirements() {
        assertEquals(85, ScanImages.JPEG_QUALITY)
        assertEquals(2000, ScanImages.MAX_SIDE_PX)
    }
}
