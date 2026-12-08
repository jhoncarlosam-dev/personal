package com.scanpdf.app.data

import android.content.ContentResolver
import android.content.ContentValues
import android.content.Context
import android.media.MediaScannerConnection
import android.net.Uri
import android.os.Build
import android.os.Environment
import android.provider.MediaStore
import com.scanpdf.app.domain.ScanFileNames
import java.io.File
import java.io.IOException

data class SavedPdf(
    val uri: Uri,
    val displayName: String,
)

/**
 * Copies a PDF into Documents/ScanPDF. From Android 10 on, MediaStore creates
 * that file without a storage permission. Android 8 and 9 have no scoped
 * Documents API, so the legacy path is attempted and fails closed if the
 * platform refuses it.
 */
class DocumentSaver(private val context: Context) {
    fun save(source: File, requestedFileName: String): SavedPdf {
        return if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {
            saveWithMediaStore(source, requestedFileName)
        } else {
            saveLegacyPublicDocuments(source, requestedFileName)
        }
    }

    private fun saveWithMediaStore(source: File, requestedFileName: String): SavedPdf {
        val resolver = context.contentResolver
        val displayName = ScanFileNames.uniqueName(requestedFileName) { name ->
            displayNameExists(resolver, name)
        }
        val collection = MediaStore.Files.getContentUri(MediaStore.VOLUME_EXTERNAL_PRIMARY)
        val values = ContentValues().apply {
            put(MediaStore.MediaColumns.DISPLAY_NAME, displayName)
            put(MediaStore.MediaColumns.MIME_TYPE, PDF_MIME)
            put(MediaStore.MediaColumns.RELATIVE_PATH, relativePath())
            put(MediaStore.MediaColumns.IS_PENDING, 1)
        }
        val uri = resolver.insert(collection, values)
            ?: throw IOException("Could not create a file in Documents/ScanPDF")
        try {
            resolver.openOutputStream(uri)?.use { output ->
                source.inputStream().use { input -> input.copyTo(output) }
            } ?: throw IOException("Could not open Documents/ScanPDF")
            val published = ContentValues().apply {
                put(MediaStore.MediaColumns.IS_PENDING, 0)
            }
            if (resolver.update(uri, published, null, null) == 0) {
                throw IOException("Could not finish saving the PDF")
            }
            return SavedPdf(uri, displayNameOf(resolver, uri, displayName))
        } catch (error: Exception) {
            resolver.delete(uri, null, null)
            throw error
        }
    }

    private fun saveLegacyPublicDocuments(source: File, requestedFileName: String): SavedPdf {
        try {
            val directory = File(
                Environment.getExternalStoragePublicDirectory(Environment.DIRECTORY_DOCUMENTS),
                FOLDER_NAME,
            )
            if (!directory.exists() && !directory.mkdirs()) {
                throw IOException("Could not create Documents/ScanPDF")
            }
            val displayName = ScanFileNames.uniqueName(requestedFileName) { name ->
                File(directory, name).exists()
            }
            val destination = File(directory, displayName)
            source.copyTo(destination, overwrite = false)
            MediaScannerConnection.scanFile(
                context,
                arrayOf(destination.absolutePath),
                arrayOf(PDF_MIME),
                null,
            )
            return SavedPdf(Uri.fromFile(destination), displayName)
        } catch (error: SecurityException) {
            throw IOException("Documents/ScanPDF is not writable on this Android version", error)
        }
    }

    private fun displayNameExists(resolver: ContentResolver, displayName: String): Boolean {
        val collection = MediaStore.Files.getContentUri(MediaStore.VOLUME_EXTERNAL_PRIMARY)
        val projection = arrayOf(MediaStore.MediaColumns._ID)
        val selection =
            "${MediaStore.MediaColumns.DISPLAY_NAME} = ? AND ${MediaStore.MediaColumns.RELATIVE_PATH} = ?"
        return storedRelativePaths().any { path ->
            resolver.query(collection, projection, selection, arrayOf(displayName, path), null)
                ?.use { cursor -> cursor.moveToFirst() } == true
        }
    }

    private fun displayNameOf(resolver: ContentResolver, uri: Uri, fallback: String): String {
        resolver.query(uri, arrayOf(MediaStore.MediaColumns.DISPLAY_NAME), null, null, null)
            ?.use { cursor ->
                if (cursor.moveToFirst()) {
                    val name = cursor.getString(0)
                    if (!name.isNullOrBlank()) return name
                }
            }
        return fallback
    }

    private fun relativePath(): String = "${Environment.DIRECTORY_DOCUMENTS}/$FOLDER_NAME/"

    private fun storedRelativePaths(): List<String> {
        val withSlash = relativePath()
        return listOf(withSlash, withSlash.trimEnd('/'))
    }

    private companion object {
        const val FOLDER_NAME = "ScanPDF"
        const val PDF_MIME = "application/pdf"
    }
}
