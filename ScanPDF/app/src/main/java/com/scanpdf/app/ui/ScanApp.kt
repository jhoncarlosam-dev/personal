package com.scanpdf.app.ui

import android.content.ActivityNotFoundException
import android.content.Context
import androidx.activity.compose.BackHandler
import androidx.compose.foundation.background
import androidx.compose.foundation.isSystemInDarkTheme
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.WindowInsets
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.safeDrawing
import androidx.compose.foundation.layout.windowInsetsPadding
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.SnackbarHost
import androidx.compose.material3.SnackbarHostState
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.SideEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.remember
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalView
import androidx.core.view.WindowCompat
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import androidx.lifecycle.viewmodel.compose.viewModel
import com.scanpdf.app.R
import com.scanpdf.app.data.PdfIntents
import com.scanpdf.app.ui.camera.CameraScreen
import com.scanpdf.app.ui.camera.ExportStatus
import com.scanpdf.app.ui.camera.ScanSessionViewModel
import com.scanpdf.app.ui.export.ExportOverlay
import com.scanpdf.app.ui.export.NameScanDialog
import com.scanpdf.app.ui.result.ResultScreen
import com.scanpdf.app.util.findActivity
import java.io.File

@Composable
fun ScanApp(viewModel: ScanSessionViewModel = viewModel()) {
    val state by viewModel.state.collectAsStateWithLifecycle()
    val context = LocalContext.current
    val snackbarHostState = remember { SnackbarHostState() }
    val result = state.result
    SystemBars(darkBackground = result == null || isSystemInDarkTheme())

    LaunchedEffect(viewModel) {
        viewModel.messages.collect { message ->
            snackbarHostState.showSnackbar(message)
        }
    }

    val blockBack = state.exportStatus is ExportStatus.Running || state.isSaving
    BackHandler(enabled = blockBack || result != null) {
        if (!blockBack && result != null) viewModel.startNewScan()
    }

    Box(
        modifier = Modifier
            .fillMaxSize()
            .background(
                if (result == null) Color.Black else MaterialTheme.colorScheme.background,
            ),
    ) {
        if (result == null) {
            CameraScreen(viewModel = viewModel, state = state)
        } else {
            ResultScreen(
                result = result,
                isSaving = state.isSaving,
                onSave = viewModel::saveToDevice,
                onShare = {
                    deliverPdf(
                        context = context,
                        viewModel = viewModel,
                        path = result.filePath,
                        displayName = result.displayName,
                        share = true,
                    )
                },
                onOpen = {
                    deliverPdf(
                        context = context,
                        viewModel = viewModel,
                        path = result.filePath,
                        displayName = result.displayName,
                        share = false,
                    )
                },
                onNewScan = viewModel::startNewScan,
            )
        }

        if (state.showNameDialog && result == null) {
            NameScanDialog(
                name = state.nameDraft,
                error = state.nameError,
                onNameChange = viewModel::onNameChange,
                onConfirm = viewModel::confirmName,
                onDismiss = viewModel::dismissNameDialog,
            )
        }

        val exportStatus = state.exportStatus
        if (exportStatus is ExportStatus.Running) {
            ExportOverlay(exportStatus)
        }

        SnackbarHost(
            hostState = snackbarHostState,
            modifier = Modifier
                .align(Alignment.TopCenter)
                .windowInsetsPadding(WindowInsets.safeDrawing),
        )
    }
}

@Composable
private fun SystemBars(darkBackground: Boolean) {
    val view = LocalView.current
    if (view.isInEditMode) return
    SideEffect {
        val window = view.context.findActivity().window
        val controller = WindowCompat.getInsetsController(window, view)
        controller.isAppearanceLightStatusBars = !darkBackground
        controller.isAppearanceLightNavigationBars = !darkBackground
    }
}

private fun deliverPdf(
    context: Context,
    viewModel: ScanSessionViewModel,
    path: String,
    displayName: String,
    share: Boolean,
) {
    val file = File(path)
    if (!file.isFile) {
        viewModel.reportMessage(context.getString(R.string.pdf_missing))
        return
    }
    try {
        if (share) {
            PdfIntents.share(context, file, displayName)
        } else {
            PdfIntents.open(context, file, displayName)
        }
    } catch (_: ActivityNotFoundException) {
        val message = if (share) R.string.share_failed else R.string.no_pdf_app
        viewModel.reportMessage(context.getString(message))
    } catch (_: Exception) {
        viewModel.reportMessage(context.getString(R.string.share_failed))
    }
}
