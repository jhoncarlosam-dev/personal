package com.scanpdf.app.ui.theme

import androidx.compose.material3.darkColorScheme
import androidx.compose.material3.lightColorScheme
import androidx.compose.ui.graphics.Color

val ScannerAccent = Color(0xFF8ED7BE)
val ScannerOnAccent = Color(0xFF06241C)

private val Ink = Color(0xFF0E6B4F)
private val InkDark = Color(0xFF8ED7BE)
private val Paper = Color(0xFFF6F4EF)
private val PaperDark = Color(0xFF101412)
private val InkContainer = Color(0xFFB7F0DC)
private val OnInkContainer = Color(0xFF002117)

val LightColors = lightColorScheme(
    primary = Ink,
    onPrimary = Color.White,
    primaryContainer = InkContainer,
    onPrimaryContainer = OnInkContainer,
    secondary = Color(0xFF4A6358),
    onSecondary = Color.White,
    background = Paper,
    onBackground = Color(0xFF1B1C19),
    surface = Paper,
    onSurface = Color(0xFF1B1C19),
    surfaceVariant = Color(0xFFE4E2D8),
    onSurfaceVariant = Color(0xFF424843),
    error = Color(0xFFBA1A1A),
    onError = Color.White,
)

val DarkColors = darkColorScheme(
    primary = InkDark,
    onPrimary = Color(0xFF003828),
    primaryContainer = Color(0xFF00513C),
    onPrimaryContainer = InkContainer,
    secondary = Color(0xFFB1CCBF),
    onSecondary = Color(0xFF1C352C),
    background = PaperDark,
    onBackground = Color(0xFFE4E3DE),
    surface = PaperDark,
    onSurface = Color(0xFFE4E3DE),
    surfaceVariant = Color(0xFF3F4944),
    onSurfaceVariant = Color(0xFFC0C8C2),
    error = Color(0xFFFFB4AB),
    onError = Color(0xFF690005),
)
