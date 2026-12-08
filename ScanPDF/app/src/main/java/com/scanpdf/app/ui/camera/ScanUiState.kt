package com.scanpdf.app.ui.camera

import com.scanpdf.app.domain.ExportResult
import com.scanpdf.app.domain.FlashMode
import com.scanpdf.app.domain.NameError
import com.scanpdf.app.domain.ScanPage

sealed interface ExportStatus {
    data object Idle : ExportStatus
    data class Running(val completed: Int, val total: Int) : ExportStatus
}

data class ScanUiState(
    val pages: List<ScanPage> = emptyList(),
    val flashMode: FlashMode = FlashMode.Off,
    val hasFlashUnit: Boolean = true,
    val isCameraReady: Boolean = false,
    val storageReady: Boolean = false,
    val isCapturing: Boolean = false,
    val retakePageId: String? = null,
    val showNameDialog: Boolean = false,
    val nameDraft: String = "",
    val nameError: NameError? = null,
    val exportStatus: ExportStatus = ExportStatus.Idle,
    val result: ExportResult? = null,
    val isSaving: Boolean = false,
)
