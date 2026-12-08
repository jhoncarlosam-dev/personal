package com.scanpdf.app.ui.camera

import android.app.Application
import android.util.Log
import androidx.lifecycle.AndroidViewModel
import androidx.lifecycle.SavedStateHandle
import androidx.lifecycle.viewModelScope
import com.scanpdf.app.R
import com.scanpdf.app.data.DocumentSaver
import com.scanpdf.app.data.ImageCompressor
import com.scanpdf.app.data.PdfExporter
import com.scanpdf.app.domain.ExportResult
import com.scanpdf.app.domain.FlashMode
import com.scanpdf.app.domain.NameValidation
import com.scanpdf.app.domain.ScanFileNames
import com.scanpdf.app.domain.ScanPage
import java.io.File
import java.time.LocalDateTime
import java.util.UUID
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.ensureActive
import kotlinx.coroutines.flow.MutableSharedFlow
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.SharedFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asSharedFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import org.json.JSONArray
import org.json.JSONObject

class ScanSessionViewModel(
    application: Application,
    private val savedStateHandle: SavedStateHandle,
) : AndroidViewModel(application) {
    private val compressor = ImageCompressor()
    private val exporter = PdfExporter()
    private val documentSaver = DocumentSaver(application)

    private val sessionId: String = savedStateHandle.get<String>(KEY_SESSION)
        ?: UUID.randomUUID().toString().also { savedStateHandle[KEY_SESSION] = it }

    private val sessionDir: File
        get() = File(getApplication<Application>().cacheDir, "scans/$sessionId").apply { mkdirs() }

    private val exportDir: File
        get() = File(getApplication<Application>().cacheDir, "exports").apply { mkdirs() }

    private val _state = MutableStateFlow(ScanUiState())
    val state: StateFlow<ScanUiState> = _state.asStateFlow()

    private val _messages = MutableSharedFlow<String>(extraBufferCapacity = 16)
    val messages: SharedFlow<String> = _messages.asSharedFlow()

    init {
        val pages = restorePages()
        val result = restoreResult()
        _state.value = ScanUiState(pages = pages, result = result)
        viewModelScope.launch(Dispatchers.IO) {
            runCatching { cleanStaleFiles(pages, result) }
                .onFailure { error -> Log.w(TAG, "Cache cleanup failed", error) }
            _state.update { it.copy(storageReady = true) }
        }
    }

    fun cycleFlash() {
        _state.update { state ->
            if (!state.hasFlashUnit) return@update state
            val next = when (state.flashMode) {
                FlashMode.Off -> FlashMode.On
                FlashMode.On -> FlashMode.Auto
                FlashMode.Auto -> FlashMode.Off
            }
            state.copy(flashMode = next)
        }
    }

    fun setCameraReady(ready: Boolean) {
        _state.update { it.copy(isCameraReady = ready) }
    }

    fun setFlashAvailable(available: Boolean) {
        _state.update { state ->
            state.copy(
                hasFlashUnit = available,
                flashMode = if (available) state.flashMode else FlashMode.Off,
            )
        }
    }

    fun prepareCaptureFile(): File? {
        val state = _state.value
        val busy = state.isCapturing ||
            state.showNameDialog ||
            state.result != null ||
            !state.storageReady ||
            state.exportStatus is ExportStatus.Running
        if (busy) return null
        val file = File(sessionDir, "raw-${UUID.randomUUID()}.jpg")
        file.parentFile?.mkdirs()
        _state.update { it.copy(isCapturing = true) }
        return file
    }

    fun abandonCapture(raw: File) {
        raw.delete()
        _state.update { it.copy(isCapturing = false) }
    }

    fun onCaptureFailed(raw: File, interrupted: Boolean) {
        raw.delete()
        _state.update { it.copy(isCapturing = false) }
        val message = if (interrupted) R.string.capture_interrupted else R.string.capture_failed
        reportMessage(getApplication<Application>().getString(message))
    }

    fun onPhotoCaptured(raw: File) {
        val replacePageId = _state.value.retakePageId
        viewModelScope.launch {
            val destination = File(sessionDir, "${UUID.randomUUID()}.jpg")
            try {
                withContext(Dispatchers.IO) {
                    compressor.compress(raw, destination)
                    raw.delete()
                }
                val previous = _state.value.pages.find { it.id == replacePageId }
                _state.update { state ->
                    val target = replacePageId?.let { id -> state.pages.find { it.id == id } }
                    when {
                        replacePageId != null && target == null -> state.copy(isCapturing = false)
                        target != null -> state.copy(
                            pages = state.pages.map { page ->
                                if (page.id == target.id) {
                                    page.copy(
                                        filePath = destination.absolutePath,
                                        version = page.version + 1,
                                    )
                                } else {
                                    page
                                }
                            },
                            retakePageId = null,
                            isCapturing = false,
                        )
                        else -> state.copy(
                            pages = state.pages + ScanPage(
                                id = UUID.randomUUID().toString(),
                                filePath = destination.absolutePath,
                                version = 0,
                            ),
                            isCapturing = false,
                        )
                    }
                }
                val kept = _state.value.pages.any { it.filePath == destination.absolutePath }
                if (!kept) {
                    destination.delete()
                } else if (previous != null && previous.filePath != destination.absolutePath) {
                    File(previous.filePath).delete()
                }
                persistSession()
            } catch (error: CancellationException) {
                raw.delete()
                destination.delete()
                throw error
            } catch (error: Exception) {
                Log.e(TAG, "Could not store the photo", error)
                raw.delete()
                destination.delete()
                _state.update { it.copy(isCapturing = false) }
                reportMessage(getApplication<Application>().getString(R.string.compress_failed))
            }
        }
    }

    fun deletePage(pageId: String) {
        val page = _state.value.pages.find { it.id == pageId } ?: return
        _state.update { state ->
            state.copy(
                pages = state.pages.filterNot { it.id == pageId },
                retakePageId = state.retakePageId.takeUnless { it == pageId },
            )
        }
        persistSession()
        File(page.filePath).delete()
    }

    fun requestRetake(pageId: String) {
        if (_state.value.pages.none { it.id == pageId }) return
        _state.update { it.copy(retakePageId = pageId) }
    }

    fun cancelRetake() {
        _state.update { it.copy(retakePageId = null) }
    }

    fun onFinish() {
        val state = _state.value
        if (state.pages.isEmpty() || state.isCapturing || state.exportStatus is ExportStatus.Running) {
            return
        }
        _state.update {
            it.copy(
                showNameDialog = true,
                nameDraft = ScanFileNames.defaultBaseName(LocalDateTime.now()),
                nameError = null,
                retakePageId = null,
            )
        }
    }

    fun onNameChange(value: String) {
        _state.update { it.copy(nameDraft = value, nameError = null) }
    }

    fun dismissNameDialog() {
        _state.update { it.copy(showNameDialog = false, nameError = null) }
    }

    fun confirmName() {
        when (val validation = ScanFileNames.validate(_state.value.nameDraft)) {
            is NameValidation.Valid -> {
                _state.update { it.copy(showNameDialog = false, nameError = null, retakePageId = null) }
                export(validation.fileName)
            }
            is NameValidation.Invalid -> {
                _state.update { it.copy(nameError = validation.error) }
            }
        }
    }

    fun saveToDevice() {
        val result = _state.value.result ?: return
        if (_state.value.isSaving) return
        if (result.savedDisplayName != null) {
            reportMessage(getApplication<Application>().getString(R.string.already_saved))
            return
        }
        val source = File(result.filePath)
        if (!source.isFile) {
            reportMessage(getApplication<Application>().getString(R.string.pdf_missing))
            return
        }
        _state.update { it.copy(isSaving = true) }
        viewModelScope.launch {
            val saved = withContext(Dispatchers.IO) {
                runCatching { documentSaver.save(source, result.displayName) }
            }
            saved.onSuccess { pdf ->
                _state.update { state ->
                    state.copy(
                        isSaving = false,
                        result = result.copy(savedDisplayName = pdf.displayName),
                    )
                }
                persistSession()
                val message = if (pdf.displayName == result.displayName) {
                    getApplication<Application>().getString(R.string.saved_message)
                } else {
                    getApplication<Application>().getString(R.string.saved_renamed_message, pdf.displayName)
                }
                reportMessage(message)
            }.onFailure { error ->
                Log.e(TAG, "Save failed", error)
                _state.update { it.copy(isSaving = false) }
                reportMessage(getApplication<Application>().getString(R.string.save_failed))
            }
        }
    }

    fun startNewScan() {
        val existing = _state.value.result?.filePath
        _state.update {
            it.copy(
                result = null,
                pages = emptyList(),
                retakePageId = null,
                exportStatus = ExportStatus.Idle,
                showNameDialog = false,
                nameError = null,
                isSaving = false,
            )
        }
        persistSession()
        if (existing != null) {
            viewModelScope.launch(Dispatchers.IO) { File(existing).delete() }
        }
    }

    fun reportMessage(message: String) {
        _messages.tryEmit(message)
    }

    private fun export(fileName: String) {
        val snapshot = _state.value
        if (snapshot.pages.isEmpty() || snapshot.isCapturing) return
        if (snapshot.exportStatus is ExportStatus.Running) return
        val pages = snapshot.pages.toList()
        // Block the shutter before the first suspend, so a second tap cannot
        // capture into a session that is about to be deleted.
        _state.update { it.copy(exportStatus = ExportStatus.Running(0, pages.size)) }
        viewModelScope.launch {
            val partial = File(exportDir, "${UUID.randomUUID()}.partial")
            val output = File(exportDir, fileName)
            var committed = false
            var replaced = false
            try {
                withContext(Dispatchers.IO) {
                    val context = coroutineContext
                    exporter.export(pages.map { File(it.filePath) }, partial) { completed, total ->
                        context.ensureActive()
                        _state.update { it.copy(exportStatus = ExportStatus.Running(completed, total)) }
                    }
                    context.ensureActive()
                    if (output.exists() && !output.delete()) {
                        error("Could not replace the previous export")
                    }
                    replaced = true
                    if (!partial.renameTo(output)) {
                        partial.copyTo(output, overwrite = true)
                        partial.delete()
                    }
                }
                _state.update {
                    it.copy(
                        pages = emptyList(),
                        retakePageId = null,
                        isCapturing = false,
                        exportStatus = ExportStatus.Idle,
                        result = ExportResult(
                            filePath = output.absolutePath,
                            displayName = fileName,
                            pageCount = pages.size,
                        ),
                    )
                }
                committed = true
                persistSession()
                withContext(Dispatchers.IO) {
                    pages.forEach { File(it.filePath).delete() }
                    sessionDir.listFiles()?.forEach { it.delete() }
                    exportDir.listFiles()?.forEach { file ->
                        if (file.absolutePath != output.absolutePath) file.delete()
                    }
                }
            } catch (error: CancellationException) {
                if (!committed) {
                    partial.delete()
                    if (replaced) output.delete()
                    _state.update { it.copy(exportStatus = ExportStatus.Idle) }
                }
                throw error
            } catch (error: Exception) {
                Log.e(TAG, "Export failed", error)
                if (!committed) {
                    partial.delete()
                    if (replaced) output.delete()
                    _state.update { it.copy(exportStatus = ExportStatus.Idle) }
                    reportMessage(getApplication<Application>().getString(R.string.export_failed))
                }
            }
        }
    }

    private fun cleanStaleFiles(pages: List<ScanPage>, result: ExportResult?) {
        val scansRoot = File(getApplication<Application>().cacheDir, "scans")
        scansRoot.listFiles()?.forEach { dir ->
            if (dir.name != sessionId) dir.deleteRecursively()
        }
        val keepPages = pages.map { it.filePath }.toSet()
        sessionDir.listFiles()?.forEach { file ->
            if (file.absolutePath !in keepPages) file.delete()
        }
        val keepPdf = result?.filePath
        exportDir.listFiles()?.forEach { file ->
            if (file.absolutePath != keepPdf) file.delete()
        }
    }

    private fun persistSession(state: ScanUiState = _state.value) {
        savedStateHandle[KEY_PAGES] = encode(state.pages)
        val result = state.result
        if (result == null) {
            savedStateHandle.remove<String>(KEY_RESULT_PATH)
            savedStateHandle.remove<String>(KEY_RESULT_NAME)
            savedStateHandle.remove<Int>(KEY_RESULT_COUNT)
            savedStateHandle.remove<String>(KEY_SAVED_NAME)
        } else {
            savedStateHandle[KEY_RESULT_PATH] = result.filePath
            savedStateHandle[KEY_RESULT_NAME] = result.displayName
            savedStateHandle[KEY_RESULT_COUNT] = result.pageCount
            if (result.savedDisplayName == null) {
                savedStateHandle.remove<String>(KEY_SAVED_NAME)
            } else {
                savedStateHandle[KEY_SAVED_NAME] = result.savedDisplayName
            }
        }
    }

    private fun restorePages(): List<ScanPage> {
        val raw = savedStateHandle.get<String>(KEY_PAGES) ?: return emptyList()
        return runCatching {
            val array = JSONArray(raw)
            buildList {
                for (index in 0 until array.length()) {
                    val item = array.getJSONObject(index)
                    val path = item.getString("path")
                    if (File(path).isFile) {
                        add(
                            ScanPage(
                                id = item.getString("id"),
                                filePath = path,
                                version = item.getInt("version"),
                            ),
                        )
                    }
                }
            }
        }.getOrDefault(emptyList())
    }

    private fun restoreResult(): ExportResult? {
        val path = savedStateHandle.get<String>(KEY_RESULT_PATH) ?: return null
        val name = savedStateHandle.get<String>(KEY_RESULT_NAME) ?: return null
        val count = savedStateHandle.get<Int>(KEY_RESULT_COUNT) ?: return null
        if (!File(path).isFile || count <= 0) return null
        return ExportResult(
            filePath = path,
            displayName = name,
            pageCount = count,
            savedDisplayName = savedStateHandle.get<String>(KEY_SAVED_NAME),
        )
    }

    private fun encode(pages: List<ScanPage>): String {
        val array = JSONArray()
        pages.forEach { page ->
            array.put(
                JSONObject()
                    .put("id", page.id)
                    .put("path", page.filePath)
                    .put("version", page.version),
            )
        }
        return array.toString()
    }

    private companion object {
        const val TAG = "ScanPDF"
        const val KEY_SESSION = "session_id"
        const val KEY_PAGES = "pages"
        const val KEY_RESULT_PATH = "result_path"
        const val KEY_RESULT_NAME = "result_name"
        const val KEY_RESULT_COUNT = "result_count"
        const val KEY_SAVED_NAME = "saved_name"
    }
}
