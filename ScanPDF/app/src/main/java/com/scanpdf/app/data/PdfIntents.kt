package com.scanpdf.app.data

import android.content.ClipData
import android.content.Context
import android.content.Intent
import android.net.Uri
import androidx.core.content.FileProvider
import com.scanpdf.app.R
import com.scanpdf.app.util.findActivity
import java.io.File

object PdfIntents {
    fun share(context: Context, file: File, displayName: String) {
        val uri = contentUri(context, file)
        val send = Intent(Intent.ACTION_SEND).apply {
            type = PDF_MIME
            putExtra(Intent.EXTRA_STREAM, uri)
            putExtra(Intent.EXTRA_SUBJECT, displayName)
            putExtra(Intent.EXTRA_TITLE, displayName)
            clipData = ClipData.newRawUri(displayName, uri)
            addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION)
        }
        val chooser = Intent.createChooser(send, context.getString(R.string.share_chooser)).apply {
            addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION)
        }
        context.findActivity().startActivity(chooser)
    }

    fun open(context: Context, file: File, displayName: String) {
        val uri = contentUri(context, file)
        val view = Intent(Intent.ACTION_VIEW).apply {
            setDataAndType(uri, PDF_MIME)
            clipData = ClipData.newRawUri(displayName, uri)
            addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION)
        }
        context.findActivity().startActivity(view)
    }

    private fun contentUri(context: Context, file: File): Uri {
        return FileProvider.getUriForFile(
            context,
            "${context.packageName}.fileprovider",
            file,
        )
    }

    private const val PDF_MIME = "application/pdf"
}
