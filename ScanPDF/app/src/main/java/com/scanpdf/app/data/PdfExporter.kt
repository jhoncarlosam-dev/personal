package com.scanpdf.app.data

import android.graphics.BitmapFactory
import android.graphics.Canvas
import android.graphics.Color
import android.graphics.Paint
import android.graphics.RectF
import android.graphics.pdf.PdfDocument
import com.scanpdf.app.domain.PageLayout
import java.io.File
import java.io.FileOutputStream
import java.io.IOException

class PdfExporter {
    /**
     * Writes one A4 page per photo. [android.graphics.pdf.PdfDocument] sizes the
     * page in points, and Skia stores the bitmap as an image scaled into [PageLayout.fit],
     * so the sheet stays A4 and the photo keeps its pixels and aspect ratio.
     */
    fun export(
        pages: List<File>,
        destination: File,
        onProgress: (completed: Int, total: Int) -> Unit,
    ) {
        if (pages.isEmpty()) throw IllegalArgumentException("No pages to export")
        val document = PdfDocument()
        val paint = Paint(Paint.ANTI_ALIAS_FLAG or Paint.FILTER_BITMAP_FLAG).apply {
            isFilterBitmap = true
        }
        try {
            onProgress(0, pages.size)
            pages.forEachIndexed { index, file ->
                drawPage(document, file, index + 1, paint)
                onProgress(index + 1, pages.size)
            }
            destination.parentFile?.mkdirs()
            FileOutputStream(destination).use { output -> document.writeTo(output) }
        } finally {
            document.close()
        }
    }

    private fun drawPage(document: PdfDocument, file: File, pageNumber: Int, paint: Paint) {
        val bitmap = BitmapFactory.decodeFile(file.absolutePath)
            ?: throw IOException("Could not read a scanned page")
        try {
            val (pageWidth, pageHeight) = PageLayout.pageSizeFor(bitmap.width, bitmap.height)
            val info = PdfDocument.PageInfo.Builder(pageWidth, pageHeight, pageNumber).create()
            val page = document.startPage(info)
            try {
                val canvas: Canvas = page.canvas
                canvas.drawColor(Color.WHITE)
                val fitted = PageLayout.fit(bitmap.width, bitmap.height, pageWidth, pageHeight)
                canvas.drawBitmap(
                    bitmap,
                    null,
                    RectF(fitted.left, fitted.top, fitted.right, fitted.bottom),
                    paint,
                )
            } finally {
                document.finishPage(page)
            }
        } finally {
            bitmap.recycle()
        }
    }
}
