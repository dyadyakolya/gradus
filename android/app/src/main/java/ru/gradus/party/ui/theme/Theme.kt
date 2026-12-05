package ru.gradus.party.ui.theme

import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.darkColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.ui.graphics.Color

private val GradusColors = darkColorScheme(
    primary = Accent,
    onPrimary = Color(0xFF1A1207),
    secondary = TextDim,
    onSecondary = Bg,
    background = Bg,
    onBackground = TextMain,
    surface = SurfaceDark,
    onSurface = TextMain,
    surfaceVariant = SurfaceHi,
    onSurfaceVariant = TextDim,
    error = DangerSoft,
    onError = Color.White
)

@Composable
fun GradusTheme(content: @Composable () -> Unit) {
    MaterialTheme(
        colorScheme = GradusColors,
        typography = GradusType,
        content = content
    )
}
