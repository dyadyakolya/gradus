package ru.gradus.party.ui

import androidx.compose.runtime.Composable
import ru.gradus.party.game.Game
import ru.gradus.party.game.Stage

@Composable
fun App() {
    when (Game.stage) {
        Stage.HOME -> HomeScreen()
        Stage.THEMES -> ThemesScreen()
        Stage.PHASE -> PhaseScreen()
        Stage.PLAY -> PlayScreen()
        Stage.FINAL -> FinalScreen()
    }
}
