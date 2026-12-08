package com.scanpdf.app.domain

import org.junit.Assert.assertEquals
import org.junit.Test

class ImageSizingTest {
    @Test
    fun inSampleSize_keepsEnoughPixelsForTheFinalScale() {
        assertEquals(2, ImageSizing.inSampleSize(4000, 3000, 2000))
        assertEquals(4, ImageSizing.inSampleSize(8000, 2000, 2000))
        assertEquals(1, ImageSizing.inSampleSize(2000, 1500, 2000))
        assertEquals(1, ImageSizing.inSampleSize(3999, 1000, 2000))
    }

    @Test
    fun targetSize_limitsTheLongestSideWithoutUpscaling() {
        assertEquals(2000 to 1500, ImageSizing.targetSize(4000, 3000, 2000))
        assertEquals(2000 to 500, ImageSizing.targetSize(8000, 2000, 2000))
        assertEquals(1200 to 800, ImageSizing.targetSize(1200, 800, 2000))
    }
}
