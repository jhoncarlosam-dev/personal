package com.scanpdf.app.ui.camera

import android.util.Log
import android.util.Size
import androidx.camera.compose.CameraXViewfinder
import androidx.camera.core.Camera
import androidx.camera.core.CameraInfoUnavailableException
import androidx.camera.core.CameraSelector
import androidx.camera.core.CameraState
import androidx.camera.core.ImageCapture
import androidx.camera.core.Preview
import androidx.camera.core.SessionConfig
import androidx.camera.core.SurfaceRequest
import androidx.camera.core.resolutionselector.AspectRatioStrategy
import androidx.camera.core.resolutionselector.ResolutionSelector
import androidx.camera.core.resolutionselector.ResolutionStrategy
import androidx.camera.lifecycle.ProcessCameraProvider
import androidx.camera.lifecycle.awaitInstance
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.LocalConfiguration
import androidx.compose.ui.platform.LocalContext
import androidx.concurrent.futures.await
import androidx.core.content.ContextCompat
import androidx.core.util.Consumer
import androidx.lifecycle.compose.LocalLifecycleOwner
import com.scanpdf.app.domain.FlashMode
import com.scanpdf.app.util.displayRotation
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.NonCancellable
import kotlinx.coroutines.awaitCancellation
import kotlinx.coroutines.withContext

private class CameraCallbacks {
    var onStreamingChanged: (Boolean) -> Unit = {}
    var onFlashAvailable: (Boolean) -> Unit = {}
    var onCameraError: (Int) -> Unit = {}
    var onImageCaptureChanged: (ImageCapture?) -> Unit = {}
}

@Composable
fun DocumentCamera(
    flashMode: FlashMode,
    modifier: Modifier = Modifier,
    onStreamingChanged: (Boolean) -> Unit,
    onFlashAvailable: (Boolean) -> Unit,
    onCameraError: (Int) -> Unit,
    onImageCaptureChanged: (ImageCapture?) -> Unit,
) {
    val context = LocalContext.current
    val lifecycleOwner = LocalLifecycleOwner.current
    val rotation = rememberDisplayRotation()
    val callbacks = remember { CameraCallbacks() }
    callbacks.onStreamingChanged = onStreamingChanged
    callbacks.onFlashAvailable = onFlashAvailable
    callbacks.onCameraError = onCameraError
    callbacks.onImageCaptureChanged = onImageCaptureChanged

    var surfaceRequest by remember { mutableStateOf<SurfaceRequest?>(null) }
    var camera by remember { mutableStateOf<Camera?>(null) }

    val preview = remember {
        Preview.Builder()
            .setResolutionSelector(aspectRatioSelector())
            .build()
            .also { useCase ->
                useCase.setSurfaceProvider { request -> surfaceRequest = request }
            }
    }
    val imageCapture = remember {
        ImageCapture.Builder()
            .setCaptureMode(ImageCapture.CAPTURE_MODE_MAXIMIZE_QUALITY)
            .setJpegQuality(INTERMEDIATE_JPEG_QUALITY)
            .setResolutionSelector(captureResolutionSelector())
            .build()
    }

    DisposableEffect(imageCapture) {
        callbacks.onImageCaptureChanged(imageCapture)
        onDispose {
            callbacks.onImageCaptureChanged(null)
            callbacks.onStreamingChanged(false)
        }
    }

    LaunchedEffect(rotation) {
        imageCapture.targetRotation = rotation
        preview.targetRotation = rotation
    }

    LaunchedEffect(lifecycleOwner) {
        val provider = try {
            ProcessCameraProvider.awaitInstance(context)
        } catch (error: CancellationException) {
            throw error
        } catch (error: Exception) {
            Log.e(TAG, "Camera provider failed", error)
            callbacks.onCameraError(CameraState.ERROR_CAMERA_FATAL_ERROR)
            return@LaunchedEffect
        }
        val selector = selectCamera(provider)
        if (selector == null) {
            callbacks.onCameraError(CameraState.ERROR_CAMERA_FATAL_ERROR)
            return@LaunchedEffect
        }
        val session = SessionConfig(preview, imageCapture)
        try {
            val bound = provider.bindToLifecycle(lifecycleOwner, selector, session)
            camera = bound
            callbacks.onFlashAvailable(bound.cameraInfo.hasFlashUnit())
            try {
                awaitCancellation()
            } finally {
                camera = null
                withContext(NonCancellable) {
                    runCatching { provider.unbind(session) }
                }
            }
        } catch (error: CancellationException) {
            throw error
        } catch (error: Exception) {
            Log.e(TAG, "Camera bind failed", error)
            callbacks.onCameraError(CameraState.ERROR_CAMERA_FATAL_ERROR)
        }
    }

    val activeCamera = camera
    LaunchedEffect(activeCamera, flashMode) {
        val active = activeCamera ?: return@LaunchedEffect
        applyFlash(active, imageCapture, flashMode)
    }

    DisposableEffect(activeCamera) {
        val active = activeCamera ?: return@DisposableEffect onDispose {}
        val executor = ContextCompat.getMainExecutor(context)
        var lastCode: Int? = null
        val listener = Consumer<CameraState> { state ->
            val error = state.error
            if (error == null) {
                lastCode = null
            } else if (error.code != lastCode) {
                lastCode = error.code
                callbacks.onCameraError(error.code)
            }
        }
        active.cameraInfo.addCameraStateListener(executor, listener)
        onDispose { active.cameraInfo.removeCameraStateListener(listener) }
    }

    val request = surfaceRequest
    if (request != null) {
        CameraXViewfinder(
            surfaceRequest = request,
            modifier = modifier,
            contentScale = ContentScale.Fit,
            alignment = Alignment.Center,
            isTapToFocusEnabled = true,
            isPinchToZoomEnabled = true,
            onStreamStateChanged = { streamState ->
                callbacks.onStreamingChanged(streamState == Preview.STREAM_STATE_STREAMING)
            },
        )
    }
}

@Composable
private fun rememberDisplayRotation(): Int {
    val context = LocalContext.current
    val configuration = LocalConfiguration.current
    return remember(
        configuration.orientation,
        configuration.screenWidthDp,
        configuration.screenHeightDp,
    ) {
        context.displayRotation()
    }
}

private fun selectCamera(provider: ProcessCameraProvider): CameraSelector? {
    val back = CameraSelector.DEFAULT_BACK_CAMERA
    val front = CameraSelector.DEFAULT_FRONT_CAMERA
    return when {
        hasCamera(provider, back) -> back
        hasCamera(provider, front) -> front
        else -> null
    }
}

private fun hasCamera(provider: ProcessCameraProvider, selector: CameraSelector): Boolean {
    return try {
        provider.hasCamera(selector)
    } catch (_: CameraInfoUnavailableException) {
        false
    }
}

private suspend fun applyFlash(camera: Camera, imageCapture: ImageCapture, mode: FlashMode) {
    val hasFlash = camera.cameraInfo.hasFlashUnit()
    if (hasFlash) {
        // Torch stays lit through the shutter. Flash mode is ignored while the torch
        // is on, so On illuminates the page instead of adding a second strobe.
        runCatching { camera.cameraControl.enableTorch(mode == FlashMode.On).await() }
    }
    imageCapture.flashMode = when (mode) {
        FlashMode.On, FlashMode.Off -> ImageCapture.FLASH_MODE_OFF
        FlashMode.Auto -> ImageCapture.FLASH_MODE_AUTO
    }
}

private fun aspectRatioSelector(): ResolutionSelector {
    return ResolutionSelector.Builder()
        .setAspectRatioStrategy(AspectRatioStrategy.RATIO_4_3_FALLBACK_AUTO_STRATEGY)
        .build()
}

private fun captureResolutionSelector(): ResolutionSelector {
    return ResolutionSelector.Builder()
        .setAspectRatioStrategy(AspectRatioStrategy.RATIO_4_3_FALLBACK_AUTO_STRATEGY)
        .setResolutionStrategy(
            ResolutionStrategy(
                Size(4000, 3000),
                ResolutionStrategy.FALLBACK_RULE_CLOSEST_LOWER_THEN_HIGHER,
            ),
        )
        .build()
}

private const val TAG = "ScanPDF"
private const val INTERMEDIATE_JPEG_QUALITY = 95
