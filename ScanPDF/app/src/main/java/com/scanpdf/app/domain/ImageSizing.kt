package com.scanpdf.app.domain

import kotlin.math.max
import kotlin.math.roundToInt

object ImageSizing {
    /**
     * Largest power-of-two sample size that still leaves the longest side
     * at or above [maxSide], so the following exact scale-down stays sharp.
     */
    fun inSampleSize(width: Int, height: Int, maxSide: Int): Int {
        require(width > 0 && height > 0 && maxSide > 0)
        var sample = 1
        var longest = max(width, height)
        while (longest / 2 >= maxSide) {
            sample *= 2
            longest /= 2
        }
        return sample
    }

    /** Size after scaling so the longest side is at most [maxSide]. Never upscales. */
    fun targetSize(width: Int, height: Int, maxSide: Int): Pair<Int, Int> {
        require(width > 0 && height > 0 && maxSide > 0)
        val longest = max(width, height)
        if (longest <= maxSide) return width to height
        val scale = maxSide.toFloat() / longest
        val targetWidth = max(1, (width * scale).roundToInt())
        val targetHeight = max(1, (height * scale).roundToInt())
        return targetWidth to targetHeight
    }
}
