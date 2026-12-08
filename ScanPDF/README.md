# ScanPDF

ScanPDF photographs documents with the camera and exports one PDF, one photo per A4 page. The interface is English. Phase 2 (edge detection, crop, black and white, OCR) is not included.

## Stack

- Kotlin, Jetpack Compose, Material 3
- CameraX 1.7 (`camera-compose`) for preview, tap to focus, and pinch to zoom
- MVVM: one activity-scoped `ScanSessionViewModel` owns the pages, the name, and the export
- `android.graphics.pdf.PdfDocument` for the PDF (no third-party PDF library)
- Coroutines for capture compression, PDF writing, and saving
- compileSdk 37.2 (latest stable Android 17 platform), targetSdk 37, minSdk 26
- AGP 9.5.0, Kotlin 2.4.21, Compose BOM 2026.12.00

The only runtime permission is `CAMERA`. Saving uses MediaStore and does not ask for storage access.

## Flow

1. The camera screen shows a 4:3 preview fitted in the view, a shutter, and a flash control (off, torch on, auto).
2. Each photo is compressed (JPEG quality 85, longest side at most 2000 px) and added to the thumbnail strip. The counter uses the page count (“1 page”, “3 pages”).
3. Tap a thumbnail to delete that page or retake it. Retake replaces that page with the next photo.
4. Finish opens a name dialog. The default is `Scan_yyyy-MM-dd_HH-mm` in the phone’s local time. The name cannot be empty or contain `\ / : * ? " < > |`. `.pdf` is added once.
5. The PDF is built in the background. Each page is A4, portrait or landscape to match the photo, with the image centered and scaled so it is not cropped or stretched. A progress overlay stays up until the file is ready.
6. The result screen can save, share, or open the PDF.
   - Save writes `Documents/ScanPDF` through MediaStore. If that name already exists, the file is saved as `Name (1).pdf`, then `(2)`, and so on. A snackbar confirms the save.
   - Share sends `application/pdf` with `FileProvider` and `ACTION_SEND` inside a chooser, so WhatsApp, Gmail, Drive, and the other handlers on the phone are listed.
   - Open uses `ACTION_VIEW` with the same content URI.

Photos live in the app cache. The `ViewModel` and `SavedStateHandle` keep them across rotation and process death. They are deleted after a successful export. The PDF stays in cache until the next export or until New scan, so Share and Open work before Save.

On Android 8 and 9, public `Documents` is not writable without a storage permission. This app does not request one. Save is implemented for Android 10 and later, which is what the Motorola Edge 60 Fusion (Android 17) uses.

## Build and test on a phone

Use a current stable Android Studio with Android SDK Platform 37 and Build-Tools 36. Plug in the phone, enable Developer options and USB debugging, and accept the computer’s RSA prompt.

1. Open the `ScanPDF` directory (the folder that contains `settings.gradle.kts`).
2. Let Gradle sync. Android Studio writes `local.properties` with your SDK path.
3. Select the Edge 60 Fusion and run the **app** configuration.
4. Allow the camera when Android asks. If you deny it, the screen explains why and can open Settings after a permanent denial.
5. Take several photos. Rotate the phone and confirm the thumbnails are still there.
6. Delete one page and retake another.
7. Tap Finish. Accept the suggested name, then try an empty name and a name containing `:`.
8. Wait for the progress overlay. On the result screen:
   - Save, then look in the Files app under Documents/ScanPDF. Save again and confirm the “already saved” snackbar.
   - Export a second scan with the same name and confirm the saved file ends in `(1)`.
   - Share and check that the sheet lists the apps installed on the phone.
   - Open PDF and confirm a viewer shows one page per photo, without a stretched image.

From a terminal, with `JAVA_HOME` on JDK 17 or 21 and `ANDROID_HOME` pointing at the SDK:

```bash
./gradlew :app:testDebugUnitTest
./gradlew :app:assembleDebug
```

Install the debug APK with Android Studio, or `adb install -r app/build/outputs/apk/debug/app-debug.apk`.

The release build type runs R8. It is not signed. Use the debug build on a device. Add a release keystore before publishing.

## Project files

| File | Role |
| --- | --- |
| `settings.gradle.kts` | Includes the `:app` module and the Google and Maven Central repositories. |
| `build.gradle.kts` | Declares the Android and Compose plugins for the project. |
| `gradle/libs.versions.toml` | Pins AGP, Kotlin, Compose, CameraX, and the other libraries. |
| `gradle.properties` | AndroidX, official Kotlin style, non-transitive R classes. |
| `app/build.gradle.kts` | Application id `com.scanpdf.app`, SDK levels, Compose, and dependencies. |
| `app/proguard-rules.pro` | Release shrinker file. The libraries ship their own keep rules. |
| `app/src/main/AndroidManifest.xml` | Camera permission, launcher activity, FileProvider, and PDF intent queries. |
| `app/src/main/res/xml/file_paths.xml` | Exposes `cache/exports/` to FileProvider for share and open. |
| `app/src/main/res/values/strings.xml` | Every user-visible English string, including the page-count plural. |
| `app/src/main/res/values/themes.xml` | Edge-to-edge Material theme with a black window background. |
| `app/src/main/res/values/colors.xml` | Launcher icon background. |
| `app/src/main/res/drawable/ic_launcher_foreground.xml` | Adaptive icon artwork: a page with a scan line. |
| `app/src/main/res/drawable/ic_launcher_monochrome.xml` | Themed-icon silhouette. |
| `app/src/main/res/mipmap-anydpi-v26/ic_launcher.xml` | Adaptive launcher icon. |
| `app/src/main/res/mipmap-anydpi-v26/ic_launcher_round.xml` | Round adaptive launcher icon. |
| `MainActivity.kt` | One activity. Turns on edge-to-edge and hosts Compose. |
| `ui/ScanApp.kt` | Switches between the camera and the result, shows the name dialog, export progress, snackbar, and back behavior. |
| `ui/theme/Color.kt` | Paper and ink Material colors, plus the shutter accent used on the black camera screen. |
| `ui/theme/Type.kt` | Default Material 3 type scale. |
| `ui/theme/Theme.kt` | Light or dark scheme from the system setting. |
| `ui/camera/ScanUiState.kt` | Screen state: pages, flash, capture, name dialog, export progress, and result. |
| `ui/camera/ScanSessionViewModel.kt` | Pages, retake, naming, PDF export, MediaStore save, and cache cleanup. Heavy work runs on `Dispatchers.IO`. |
| `ui/camera/CameraPermission.kt` | Requests `CAMERA`, explains a denial, and opens Settings when Android will not ask again. |
| `ui/camera/DocumentCamera.kt` | Binds CameraX preview and capture, applies flash or torch, and reports stream errors. |
| `ui/camera/CameraScreen.kt` | Preview, shutter, flash, thumbnail strip, delete and retake dialog. |
| `ui/export/NameScanDialog.kt` | Name field, validation message, and Create PDF. |
| `ui/export/ExportOverlay.kt` | Blocks the screen and shows PDF progress. |
| `ui/result/ResultScreen.kt` | Save, Share, Open, and New scan. |
| `domain/ScanPage.kt` | A cached page, the flash mode, and the finished export. |
| `domain/ScanImages.kt` | JPEG quality 85 and the 2000 px longest side. |
| `domain/ImageSizing.kt` | Sample size and exact scale used before encoding a JPEG. |
| `domain/PageLayout.kt` | A4 point size and the centered, undistorted image rect. |
| `domain/ScanFileNames.kt` | Default name, character checks, `.pdf`, and the ` (1)` suffix. |
| `data/ImageCompressor.kt` | Decodes, applies EXIF rotation, scales, and writes the JPEG. |
| `data/PdfExporter.kt` | Writes one `PdfDocument` page per photo on a background thread. |
| `data/DocumentSaver.kt` | Inserts the PDF into `Documents/ScanPDF` with `IS_PENDING`, without a storage permission. |
| `data/PdfIntents.kt` | FileProvider URI, share chooser, and view intent. |
| `util/Contexts.kt` | Finds the activity and the current display rotation. |
| `app/src/test/.../ScanFileNamesTest.kt` | Name rules and the non-overwrite suffix. |
| `app/src/test/.../ImageSizingTest.kt` | Downscale math for the 2000 px limit. |
| `app/src/test/.../PageLayoutTest.kt` | A4 orientation and fit-without-distortion. |

Layout uses density-independent sizes and safe-drawing insets, so the 2712×1220 Edge 60 Fusion screen and a rotation both keep the shutter and the system bars tappable.
