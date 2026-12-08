package com.scanpdf.app.domain

import kotlin.math.abs
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test

class PageLayoutTest {
    @Test
    fun pageSize_matchesImageOrientation() {
        assertEquals(
            PageLayout.A4_LONG_SIDE to PageLayout.A4_SHORT_SIDE,
            PageLayout.pageSizeFor(4000, 3000),
        )
        assertEquals(
            PageLayout.A4_SHORT_SIDE to PageLayout.A4_LONG_SIDE,
            PageLayout.pageSizeFor(3000, 4000),
        )
    }

    @Test
    fun fit_keepsAspectRatioAndStaysInsideThePage() {
        val pageWidth = PageLayout.A4_SHORT_SIDE
        val pageHeight = PageLayout.A4_LONG_SIDE
        val rect = PageLayout.fit(3000, 4000, pageWidth, pageHeight)

        assertEquals(3000f / 4000f, rect.width / rect.height, 0.001f)
        assertTrue(rect.left >= -0.01f)
        assertTrue(rect.top >= -0.01f)
        assertTrue(rect.right <= pageWidth + 0.01f)
        assertTrue(rect.bottom <= pageHeight + 0.01f)
        assertEquals(rect.left, pageWidth - rect.right, 0.05f)
        assertEquals(rect.top, pageHeight - rect.bottom, 0.05f)
        val fillsWidth = abs(rect.width - pageWidth) < 0.05f
        val fillsHeight = abs(rect.height - pageHeight) < 0.05f
        assertTrue(fillsWidth || fillsHeight)
        assertTrue(!(fillsWidth && fillsHeight))
    }
}
