package com.scanpdf.app.ui.camera

import android.graphics.Bitmap
import android.graphics.BitmapFactory
import androidx.camera.core.CameraState
import androidx.camera.core.ImageCapture
import androidx.camera.core.ImageCaptureException
import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.BoxWithConstraints
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.WindowInsets
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.safeDrawing
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.layout.windowInsetsPadding
import androidx.compose.foundation.lazy.LazyRow
import androidx.compose.foundation.lazy.itemsIndexed
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Delete
import androidx.compose.material.icons.filled.FlashAuto
import androidx.compose.material.icons.filled.FlashOff
import androidx.compose.material.icons.filled.FlashOn
import androidx.compose.material.icons.filled.Replay
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Button
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.produceState
import androidx.compose.runtime.remember
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.ImageBitmap
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.hapticfeedback.HapticFeedbackType
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalHapticFeedback
import androidx.compose.ui.res.pluralStringResource
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.compose.ui.window.DialogProperties
import androidx.core.content.ContextCompat
import com.scanpdf.app.R
import com.scanpdf.app.domain.FlashMode
import com.scanpdf.app.domain.ImageSizing
import com.scanpdf.app.domain.ScanPage
import com.scanpdf.app.ui.theme.ScannerAccent
import com.scanpdf.app.ui.theme.ScannerOnAccent
import com.scanpdf.app.util.displayRotation
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext

@Composable
fun CameraScreen(
    viewModel: ScanSessionViewModel,
    state: ScanUiState,
) {
    val context = LocalContext.current
    val haptic = LocalHapticFeedback.current
    val permission = rememberCameraPermission()
    var imageCapture by remember { mutableStateOf<ImageCapture?>(null) }
    var selectedPageId by rememberSaveable { mutableStateOf<String?>(null) }
    var cameraProblem by remember { mutableStateOf<String?>(null) }

    val canCapture = permission.granted &&
        state.isCameraReady &&
        state.storageReady &&
        !state.isCapturing &&
        state.exportStatus is ExportStatus.Idle
    val canFinish = state.pages.isNotEmpty() &&
        !state.isCapturing &&
        state.exportStatus is ExportStatus.Idle
    val retakeIndex = state.pages.indexOfFirst { it.id == state.retakePageId }

    fun takePhoto() {
        val capture = imageCapture
        if (capture == null) return
        val file = viewModel.prepareCaptureFile() ?: return
        haptic.performHapticFeedback(HapticFeedbackType.Confirm)
        capture.targetRotation = context.displayRotation()
        val options = ImageCapture.OutputFileOptions.Builder(file).build()
        val executor = ContextCompat.getMainExecutor(context.applicationContext)
        try {
            capture.takePicture(
                options,
                executor,
                object : ImageCapture.OnImageSavedCallback {
                    override fun onImageSaved(outputFileResults: ImageCapture.OutputFileResults) {
                        viewModel.onPhotoCaptured(file)
                    }

                    override fun onError(exception: ImageCaptureException) {
                        val interrupted = exception.imageCaptureError ==
                            ImageCapture.ERROR_CAMERA_CLOSED
                        viewModel.onCaptureFailed(file, interrupted)
                    }
                },
            )
        } catch (_: Exception) {
            viewModel.onCaptureFailed(file, interrupted = false)
        }
    }

    Box(
        modifier = Modifier
            .fillMaxSize()
            .background(Color.Black),
    ) {
        if (permission.granted) {
            DocumentCamera(
                flashMode = state.flashMode,
                modifier = Modifier.fillMaxSize(),
                onStreamingChanged = { streaming ->
                    if (streaming) cameraProblem = null
                    viewModel.setCameraReady(streaming)
                },
                onFlashAvailable = viewModel::setFlashAvailable,
                onCameraError = { code ->
                    val message = cameraErrorMessage(context, code)
                    if (state.isCameraReady) {
                        viewModel.reportMessage(message)
                    } else {
                        cameraProblem = message
                    }
                },
                onImageCaptureChanged = { imageCapture = it },
            )
        }

        Box(
            modifier = Modifier
                .fillMaxWidth()
                .height(140.dp)
                .background(
                    Brush.verticalGradient(
                        listOf(Color.Black.copy(alpha = 0.72f), Color.Transparent),
                    ),
                ),
        )
        Box(
            modifier = Modifier
                .fillMaxWidth()
                .height(240.dp)
                .align(Alignment.BottomCenter)
                .background(
                    Brush.verticalGradient(
                        listOf(Color.Transparent, Color.Black.copy(alpha = 0.78f)),
                    ),
                ),
        )

        BoxWithConstraints(modifier = Modifier.fillMaxSize()) {
            val compact = maxHeight < 520.dp
            Column(
                modifier = Modifier
                    .fillMaxSize()
                    .windowInsetsPadding(WindowInsets.safeDrawing),
            ) {
                TopBar(
                    state = state,
                    canFinish = canFinish,
                    showFlash = permission.granted && state.hasFlashUnit,
                    onFlash = viewModel::cycleFlash,
                    onFinish = viewModel::onFinish,
                )
                Box(
                    modifier = Modifier
                        .weight(1f)
                        .fillMaxWidth(),
                    contentAlignment = Alignment.Center,
                ) {
                    when {
                        !permission.granted -> PermissionCard(permission)
                        !state.isCameraReady && cameraProblem != null -> Hint(cameraProblem!!)
                        !state.isCameraReady -> Hint(stringResource(R.string.camera_starting))
                        state.pages.isEmpty() && retakeIndex < 0 -> Hint(stringResource(R.string.capture_hint))
                    }
                }
                if (retakeIndex >= 0) {
                    RetakeBanner(
                        pageNumber = retakeIndex + 1,
                        onCancel = viewModel::cancelRetake,
                    )
                }
                if (state.pages.isNotEmpty()) {
                    PageStrip(
                        pages = state.pages,
                        retakePageId = state.retakePageId,
                        selectedPageId = selectedPageId,
                        onPageClick = { selectedPageId = it },
                    )
                }
                if (permission.granted) {
                    Shutter(
                        enabled = canCapture,
                        busy = state.isCapturing,
                        compact = compact,
                        onClick = ::takePhoto,
                    )
                } else {
                    Spacer(Modifier.height(if (compact) 16.dp else 28.dp))
                }
            }
        }
    }

    val selectedIndex = state.pages.indexOfFirst { it.id == selectedPageId }
    LaunchedEffect(selectedPageId, state.pages) {
        if (selectedPageId != null && state.pages.none { it.id == selectedPageId }) {
            selectedPageId = null
        }
    }
    if (selectedIndex >= 0) {
        PageActionsDialog(
            pageNumber = selectedIndex + 1,
            onRetake = {
                viewModel.requestRetake(state.pages[selectedIndex].id)
                selectedPageId = null
            },
            onDelete = {
                viewModel.deletePage(state.pages[selectedIndex].id)
                selectedPageId = null
            },
            onDismiss = { selectedPageId = null },
        )
    }
}

@Composable
private fun TopBar(
    state: ScanUiState,
    canFinish: Boolean,
    showFlash: Boolean,
    onFlash: () -> Unit,
    onFinish: () -> Unit,
) {
    Row(
        modifier = Modifier
            .fillMaxWidth()
            .padding(horizontal = 8.dp, vertical = 8.dp),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        if (showFlash) {
            IconButton(onClick = onFlash) {
                Icon(
                    imageVector = flashIcon(state.flashMode),
                    contentDescription = stringResource(flashDescription(state.flashMode)),
                    tint = Color.White,
                )
            }
        } else {
            Spacer(Modifier.width(48.dp))
        }
        Text(
            text = pluralStringResource(R.plurals.page_count, state.pages.size, state.pages.size),
            color = Color.White,
            style = MaterialTheme.typography.titleMedium,
            textAlign = TextAlign.Center,
            modifier = Modifier.weight(1f),
        )
        Button(
            onClick = onFinish,
            enabled = canFinish,
            colors = ButtonDefaults.buttonColors(
                containerColor = ScannerAccent,
                contentColor = ScannerOnAccent,
                disabledContainerColor = Color.White.copy(alpha = 0.16f),
                disabledContentColor = Color.White.copy(alpha = 0.45f),
            ),
        ) {
            Text(stringResource(R.string.finish))
        }
    }
}

@Composable
private fun Hint(text: String) {
    Text(
        text = text,
        color = Color.White,
        style = MaterialTheme.typography.bodyLarge,
        textAlign = TextAlign.Center,
        modifier = Modifier
            .padding(horizontal = 32.dp)
            .background(Color.Black.copy(alpha = 0.45f), RoundedCornerShape(16.dp))
            .padding(horizontal = 16.dp, vertical = 12.dp),
    )
}

@Composable
private fun PermissionCard(permission: CameraPermissionState) {
    Column(
        modifier = Modifier
            .padding(horizontal = 28.dp)
            .background(Color(0xF0141816), RoundedCornerShape(24.dp))
            .padding(24.dp),
        horizontalAlignment = Alignment.CenterHorizontally,
    ) {
        Text(
            text = stringResource(R.string.permission_title),
            color = Color.White,
            style = MaterialTheme.typography.titleLarge,
            textAlign = TextAlign.Center,
        )
        Spacer(Modifier.height(8.dp))
        Text(
            text = stringResource(
                if (permission.permanentlyDenied) {
                    R.string.permission_denied
                } else {
                    R.string.permission_body
                },
            ),
            color = Color.White.copy(alpha = 0.86f),
            style = MaterialTheme.typography.bodyMedium,
            textAlign = TextAlign.Center,
        )
        Spacer(Modifier.height(16.dp))
        Button(
            onClick = if (permission.permanentlyDenied) permission.openSettings else permission.request,
            colors = ButtonDefaults.buttonColors(
                containerColor = ScannerAccent,
                contentColor = ScannerOnAccent,
            ),
        ) {
            Text(
                stringResource(
                    if (permission.permanentlyDenied) {
                        R.string.permission_settings
                    } else {
                        R.string.permission_allow
                    },
                ),
            )
        }
    }
}

@Composable
private fun RetakeBanner(pageNumber: Int, onCancel: () -> Unit) {
    Surface(
        modifier = Modifier
            .padding(horizontal = 20.dp, vertical = 8.dp)
            .fillMaxWidth(),
        color = Color.Black.copy(alpha = 0.72f),
        shape = RoundedCornerShape(50),
    ) {
        Row(
            modifier = Modifier.padding(start = 16.dp, end = 8.dp),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            Text(
                text = stringResource(R.string.retake_banner, pageNumber),
                color = Color.White,
                style = MaterialTheme.typography.bodyMedium,
                modifier = Modifier.weight(1f),
            )
            TextButton(
                onClick = onCancel,
                colors = ButtonDefaults.textButtonColors(contentColor = ScannerAccent),
            ) {
                Text(stringResource(R.string.cancel))
            }
        }
    }
}

@Composable
private fun PageStrip(
    pages: List<ScanPage>,
    retakePageId: String?,
    selectedPageId: String?,
    onPageClick: (String) -> Unit,
) {
    LazyRow(
        modifier = Modifier.fillMaxWidth(),
        contentPadding = PaddingValues(horizontal = 20.dp, vertical = 8.dp),
        horizontalArrangement = Arrangement.spacedBy(8.dp),
    ) {
        itemsIndexed(pages, key = { _, page -> page.id }) { index, page ->
            PageThumbnail(
                page = page,
                index = index,
                highlighted = page.id == retakePageId || page.id == selectedPageId,
                onClick = { onPageClick(page.id) },
            )
        }
    }
}

@Composable
private fun PageThumbnail(
    page: ScanPage,
    index: Int,
    highlighted: Boolean,
    onClick: () -> Unit,
) {
    val bitmap by produceState<ImageBitmap?>(null, page.filePath, page.version) {
        value = withContext(Dispatchers.IO) { decodeThumbnail(page.filePath) }?.asImageBitmap()
    }
    val shape = RoundedCornerShape(12.dp)
    Box(
        modifier = Modifier
            .size(72.dp)
            .border(2.dp, if (highlighted) ScannerAccent else Color.White.copy(alpha = 0.85f), shape)
            .padding(2.dp)
            .clip(RoundedCornerShape(10.dp))
            .clickable(onClick = onClick),
    ) {
        val image = bitmap
        if (image != null) {
            Image(
                bitmap = image,
                contentDescription = stringResource(R.string.cd_thumbnail, index + 1),
                contentScale = ContentScale.Crop,
                modifier = Modifier.fillMaxSize(),
            )
        } else {
            Box(Modifier.fillMaxSize().background(Color(0xFF1C1C1C)))
        }
        Text(
            text = "${index + 1}",
            color = Color.White,
            style = MaterialTheme.typography.labelSmall,
            modifier = Modifier
                .align(Alignment.BottomEnd)
                .padding(4.dp)
                .background(Color.Black.copy(alpha = 0.6f), RoundedCornerShape(6.dp))
                .padding(horizontal = 5.dp, vertical = 1.dp),
        )
    }
}

@Composable
private fun Shutter(
    enabled: Boolean,
    busy: Boolean,
    compact: Boolean,
    onClick: () -> Unit,
) {
    val size = if (compact) 68.dp else 84.dp
    val shutterDescription = stringResource(R.string.cd_shutter)
    Box(
        modifier = Modifier
            .fillMaxWidth()
            .padding(top = 8.dp, bottom = if (compact) 12.dp else 24.dp),
        contentAlignment = Alignment.Center,
    ) {
        Box(
            modifier = Modifier
                .size(size)
                .clip(CircleShape)
                .border(4.dp, Color.White.copy(alpha = if (enabled || busy) 1f else 0.4f), CircleShape)
                .semantics { contentDescription = shutterDescription }
                .clickable(enabled = enabled, onClick = onClick),
            contentAlignment = Alignment.Center,
        ) {
            if (busy) {
                CircularProgressIndicator(
                    modifier = Modifier.size(size * 0.42f),
                    color = Color.White,
                    strokeWidth = 3.dp,
                )
            } else {
                Box(
                    modifier = Modifier
                        .size(size * 0.72f)
                        .clip(CircleShape)
                        .background(Color.White.copy(alpha = if (enabled) 1f else 0.4f)),
                )
            }
        }
    }
}

@Composable
private fun PageActionsDialog(
    pageNumber: Int,
    onRetake: () -> Unit,
    onDelete: () -> Unit,
    onDismiss: () -> Unit,
) {
    AlertDialog(
        onDismissRequest = onDismiss,
        properties = DialogProperties(decorFitsSystemWindows = true),
        title = { Text(stringResource(R.string.page_actions_title, pageNumber)) },
        text = {
            Column {
                Text(stringResource(R.string.page_actions_body))
                Spacer(Modifier.height(8.dp))
                TextButton(onClick = onDelete) {
                    Icon(Icons.Filled.Delete, contentDescription = null)
                    Spacer(Modifier.width(8.dp))
                    Text(
                        stringResource(R.string.delete),
                        color = MaterialTheme.colorScheme.error,
                    )
                }
            }
        },
        confirmButton = {
            TextButton(onClick = onRetake) {
                Icon(Icons.Filled.Replay, contentDescription = null)
                Spacer(Modifier.width(8.dp))
                Text(stringResource(R.string.retake))
            }
        },
        dismissButton = {
            TextButton(onClick = onDismiss) {
                Text(stringResource(R.string.cancel))
            }
        },
    )
}

private fun flashIcon(mode: FlashMode): ImageVector {
    return when (mode) {
        FlashMode.Off -> Icons.Filled.FlashOff
        FlashMode.On -> Icons.Filled.FlashOn
        FlashMode.Auto -> Icons.Filled.FlashAuto
    }
}

private fun flashDescription(mode: FlashMode): Int {
    return when (mode) {
        FlashMode.Off -> R.string.cd_flash_off
        FlashMode.On -> R.string.cd_flash_on
        FlashMode.Auto -> R.string.cd_flash_auto
    }
}

private fun cameraErrorMessage(context: android.content.Context, code: Int): String {
    val res = when (code) {
        CameraState.ERROR_CAMERA_IN_USE,
        CameraState.ERROR_MAX_CAMERAS_IN_USE,
        -> R.string.camera_in_use
        CameraState.ERROR_CAMERA_DISABLED -> R.string.camera_disabled
        CameraState.ERROR_DO_NOT_DISTURB_MODE_ENABLED -> R.string.camera_dnd
        else -> R.string.camera_unavailable
    }
    return context.getString(res)
}

private fun decodeThumbnail(path: String): Bitmap? {
    val bounds = BitmapFactory.Options().apply { inJustDecodeBounds = true }
    BitmapFactory.decodeFile(path, bounds)
    if (bounds.outWidth <= 0 || bounds.outHeight <= 0) return null
    val sample = ImageSizing.inSampleSize(bounds.outWidth, bounds.outHeight, 240)
    return BitmapFactory.decodeFile(
        path,
        BitmapFactory.Options().apply {
            inSampleSize = sample
            inPreferredConfig = Bitmap.Config.RGB_565
        },
    )
}
