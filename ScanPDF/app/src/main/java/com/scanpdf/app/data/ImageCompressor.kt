package com.scanpdf.app.data

import android.graphics.Bitmap
import android.graphics.BitmapFactory
import android.graphics.Matrix
import androidx.exifinterface.media.ExifInterface
import com.scanpdf.app.domain.ImageSizing
import com.scanpdf.app.domain.ScanImages
import java.io.File
import java.io.FileOutputStream
import java.io.IOException

class ImageCompressor {
    fun compress(
        source: File,
        destination: File,
        maxSide: Int = ScanImages.MAX_SIDE_PX,
        quality: Int = ScanImages.JPEG_QUALITY,
    ) {
        val bounds = BitmapFactory.Options().apply { inJustDecodeBounds = true }
        BitmapFactory.decodeFile(source.absolutePath, bounds)
        if (bounds.outWidth <= 0 || bounds.outHeight <= 0) {
            throw IOException("Could not read the photo")
        }
        val sample = ImageSizing.inSampleSize(bounds.outWidth, bounds.outHeight, maxSide)
        val decoded = BitmapFactory.decodeFile(
            source.absolutePath,
            BitmapFactory.Options().apply {
                inSampleSize = sample
                inPreferredConfig = Bitmap.Config.ARGB_8888
            },
        ) ?: throw IOException("Could not decode the photo")

        // CameraX normally writes an upright JPEG. If a device leaves a rotate
        // tag instead, bake it in so the PDF page is not sideways.
        val oriented = applyExifOrientation(decoded, readOrientation(source))
        val scaled = scaleDown(oriented, maxSide)
        try {
            destination.parentFile?.mkdirs()
            val temp = File(destination.parentFile, "${destination.name}.tmp")
            try {
                FileOutputStream(temp).use { out ->
                    if (!scaled.compress(Bitmap.CompressFormat.JPEG, quality, out)) {
                        throw IOException("Could not compress the photo")
                    }
                }
                if (destination.exists() && !destination.delete()) {
                    throw IOException("Could not replace the previous photo")
                }
                if (!temp.renameTo(destination)) {
                    temp.copyTo(destination, overwrite = true)
                    temp.delete()
                }
            } catch (error: Exception) {
                temp.delete()
                throw error
            }
        } finally {
            if (!scaled.isRecycled) scaled.recycle()
        }
    }

    private fun readOrientation(source: File): Int {
        return ExifInterface(source).getAttributeInt(
            ExifInterface.TAG_ORIENTATION,
            ExifInterface.ORIENTATION_NORMAL,
        )
    }

    private fun applyExifOrientation(bitmap: Bitmap, orientation: Int): Bitmap {
        val matrix = Matrix()
        when (orientation) {
            ExifInterface.ORIENTATION_NORMAL,
            ExifInterface.ORIENTATION_UNDEFINED,
            -> return bitmap
            ExifInterface.ORIENTATION_ROTATE_90 -> matrix.postRotate(90f)
            ExifInterface.ORIENTATION_ROTATE_180 -> matrix.postRotate(180f)
            ExifInterface.ORIENTATION_ROTATE_270 -> matrix.postRotate(270f)
            ExifInterface.ORIENTATION_FLIP_HORIZONTAL -> matrix.preScale(-1f, 1f)
            ExifInterface.ORIENTATION_FLIP_VERTICAL -> matrix.preScale(1f, -1f)
            ExifInterface.ORIENTATION_TRANSPOSE -> {
                matrix.postRotate(90f)
                matrix.preScale(-1f, 1f)
            }
            ExifInterface.ORIENTATION_TRANSVERSE -> {
                matrix.postRotate(270f)
                matrix.preScale(-1f, 1f)
            }
            else -> return bitmap
        }
        val rotated = Bitmap.createBitmap(bitmap, 0, 0, bitmap.width, bitmap.height, matrix, true)
        if (rotated != bitmap) bitmap.recycle()
        return rotated
    }

    private fun scaleDown(bitmap: Bitmap, maxSide: Int): Bitmap {
        val (width, height) = ImageSizing.targetSize(bitmap.width, bitmap.height, maxSide)
        if (width == bitmap.width && height == bitmap.height) return bitmap
        val scaled = Bitmap.createScaledBitmap(bitmap, width, height, true)
        if (scaled != bitmap) bitmap.recycle()
        return scaled
    }
}
