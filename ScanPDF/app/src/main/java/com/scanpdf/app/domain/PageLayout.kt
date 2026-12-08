package com.scanpdf.app.domain

import kotlin.math.min

data class FittedRect(
    val left: Float,
    val top: Float,
    val right: Float,
    val bottom: Float,
) {
    val width: Float get() = right - left
    val height: Float get() = bottom - top
}

/**
 * A4 page geometry for [android.graphics.pdf.PdfDocument].
 * Page units are PDF points, 1/72 inch. 210mm x 297mm is 595 x 842 points.
 */
object PageLayout {
    const val A4_SHORT_SIDE = 595
    const val A4_LONG_SIDE = 842

    fun pageSizeFor(imageWidth: Int, imageHeight: Int): Pair<Int, Int> {
        require(imageWidth > 0 && imageHeight > 0)
        return if (imageWidth > imageHeight) {
            A4_LONG_SIDE to A4_SHORT_SIDE
        } else {
            A4_SHORT_SIDE to A4_LONG_SIDE
        }
    }

    /** Largest rect that fits [imageWidth] x [imageHeight] inside the page without cropping. */
    fun fit(imageWidth: Int, imageHeight: Int, pageWidth: Int, pageHeight: Int): FittedRect {
        require(imageWidth > 0 && imageHeight > 0 && pageWidth > 0 && pageHeight > 0)
        val scale = min(
            pageWidth.toFloat() / imageWidth,
            pageHeight.toFloat() / imageHeight,
        )
        val width = imageWidth * scale
        val height = imageHeight * scale
        val left = (pageWidth - width) / 2f
        val top = (pageHeight - height) / 2f
        return FittedRect(left, top, left + width, top + height)
    }
}
