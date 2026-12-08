package com.scanpdf.app.domain

data class ScanPage(
    val id: String,
    val filePath: String,
    val version: Int,
)

enum class FlashMode {
    Off,
    On,
    Auto,
}

data class ExportResult(
    val filePath: String,
    val displayName: String,
    val pageCount: Int,
    val savedDisplayName: String? = null,
)
