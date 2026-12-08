package com.scanpdf.app.domain

/**
 * Photo limits used before a page is stored. The PDF writer embeds these
 * JPEGs, so this is what keeps each document small.
 */
object ScanImages {
    const val JPEG_QUALITY = 85
    const val MAX_SIDE_PX = 2000
}
