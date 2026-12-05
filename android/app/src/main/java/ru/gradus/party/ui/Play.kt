package ru.gradus.party.ui

import android.app.Activity
import android.view.WindowManager
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.gestures.detectHorizontalDragGestures
import androidx.compose.foundation.gestures.detectTapGestures
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.systemBarsPadding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Home
import androidx.compose.material3.DropdownMenu
import androidx.compose.material3.DropdownMenuItem
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Slider
import androidx.compose.material3.SliderDefaults
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.geometry.CornerRadius
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalView
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import ru.gradus.party.game.Game
import ru.gradus.party.game.Step
import ru.gradus.party.ui.theme.Accent
import ru.gradus.party.ui.theme.Bg
import ru.gradus.party.ui.theme.SurfaceDark
import ru.gradus.party.ui.theme.SurfaceHi
import ru.gradus.party.ui.theme.TextDim
import ru.gradus.party.ui.theme.TextMain
import kotlinx.coroutines.delay

private const val SECURE_INPUT = true

@Composable
fun PlayScreen() {
    val ctx = LocalContext.current
    val view = LocalView.current

    DisposableEffect(Game.step) {
        val w = (view.context as? Activity)?.window
        val secure = Game.step == Step.INPUT && SECURE_INPUT
        if (w != null) {
            if (secure) w.setFlags(
                WindowManager.LayoutParams.FLAG_SECURE,
                WindowManager.LayoutParams.FLAG_SECURE
            ) else w.clearFlags(WindowManager.LayoutParams.FLAG_SECURE)
        }
        onDispose { }
    }

    LaunchedEffect(Game.lastSkipped) {
        if (Game.lastSkipped != null) {
            delay(5000)
            Game.lastSkipped = null
        }
    }

    LaunchedEffect(Game.timerRunning) {
        while (Game.timerRunning) {
            delay(1000)
            Game.tickTimer()
            if (Game.timerLeft <= 0) Game.timerRunning = false
        }
    }

    Box(
        modifier = Modifier
            .fillMaxSize()
            .background(Bg)
            .systemBarsPadding()
    ) {
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(horizontal = 20.dp, vertical = 12.dp)
        ) {
            TopBar()
            Box(
                modifier = Modifier.weight(1f).fillMaxWidth(),
                contentAlignment = Alignment.Center
            ) {
                when (Game.step) {
                    Step.INTRO -> CardIntro()
                    Step.INPUT -> CardInput()
                    Step.PASS -> PassScreen()
                    Step.REVEAL -> RevealScreen()
                    Step.READING -> CardReading()
                }
            }
            if (Game.step == Step.REVEAL || Game.step == Step.READING) {
                TimerBar()
            }
            BottomControls()
            if (Game.lastSkipped != null) {
                Row(
                    modifier = Modifier.fillMaxWidth().padding(top = 4.dp),
                    horizontalArrangement = Arrangement.Center,
                    verticalAlignment = Alignment.CenterVertically
                ) {
                    Caption("Пропущено.")
                    TextButton(onClick = { Game.undoSkip() }) {
                        Text("Вернуть", color = Accent, style = MaterialTheme.typography.labelSmall)
                    }
                }
            }
        }
        if (Game.candle) CandleOverlay()
    }
}

@Composable
private fun TopBar() {
    val ctx = LocalContext.current
    var menu by remember { mutableStateOf(false) }
    var askHome by remember { mutableStateOf(false) }
    Row(
        modifier = Modifier.fillMaxWidth().height(48.dp),
        verticalAlignment = Alignment.CenterVertically
    ) {
        IconButton(
            onClick = { askHome = true },
            modifier = Modifier.size(40.dp)
        ) {
            Icon(
                imageVector = Icons.Filled.Home,
                contentDescription = "Домой",
                tint = TextDim,
                modifier = Modifier.size(20.dp)
            )
        }
        Row(Modifier.weight(1f), horizontalArrangement = Arrangement.spacedBy(4.dp)) {
            repeat(Game.phaseSize.coerceAtMost(12)) { i ->
                Box(
                    Modifier
                        .size(6.dp)
                        .clip(CircleShape)
                        .background(if (i < Game.phaseProgress) Accent else SurfaceHi)
                )
            }
        }
        Caption(
            if (Game.mode.name == "EVENING") Game.phaseNames[Game.phaseIndex]
            else Game.mode.title
        )
        Box {
            TextButton(onClick = { menu = true }) {
                Text("⋯", color = TextDim, fontSize = 22.sp)
            }
            DropdownMenu(expanded = menu, onDismissRequest = { menu = false }) {
                DropdownMenuItem(
                    text = { Text("Свеча") },
                    onClick = { menu = false; Game.openCandle() }
                )
                DropdownMenuItem(
                    text = { Text("Скрыть вопрос навсегда") },
                    onClick = { menu = false; Game.block(ctx) }
                )
                DropdownMenuItem(
                    text = { Text("Закончить вечер") },
                    onClick = { menu = false; Game.stopEvening() }
                )
            }
        }
    }

    if (askHome) {
        androidx.compose.material3.AlertDialog(
            onDismissRequest = { askHome = false },
            title = { Text("Выйти на главный экран?") },
            text = { Text("Текущий вечер прервётся. Начать новый можно будет с чистого листа.") },
            confirmButton = {
                TextButton(onClick = {
                    askHome = false
                    Game.toHome()
                }) { Text("Выйти", color = Accent) }
            },
            dismissButton = {
                TextButton(onClick = { askHome = false }) { Text("Отмена", color = TextDim) }
            },
            containerColor = SurfaceDark
        )
    }
}

@Composable
private fun Question(cardText: String, poles: List<String>) {
    Column(
        horizontalAlignment = Alignment.CenterHorizontally,
        modifier = Modifier.pointerInput(Unit) {
            detectTapGestures(onLongPress = { Game.openCandle() })
        }
    ) {
        Text(
            text = cardText,
            style = MaterialTheme.typography.displayLarge,
            color = TextMain,
            textAlign = TextAlign.Center
        )
        if (poles.size == 2) {
            Spacer(Modifier.height(28.dp))
            Row(
                Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween
            ) {
                Text(poles[0], color = TextDim, style = MaterialTheme.typography.bodyLarge)
                Text(poles[1], color = TextDim, style = MaterialTheme.typography.bodyLarge)
            }
            Row(
                Modifier.fillMaxWidth().padding(top = 4.dp),
                horizontalArrangement = Arrangement.SpaceBetween
            ) {
                Caption("0")
                Caption("10")
            }
        }
    }
}

@Composable
private fun CardIntro() {
    val card = Game.card ?: return
    Question(card.text, card.poles)
}

@Composable
private fun CardReading() {
    val card = Game.card ?: return
    Column(horizontalAlignment = Alignment.CenterHorizontally) {
        Question(card.text, card.poles)
        Spacer(Modifier.height(24.dp))
        card.followups.forEach { f ->
            Text(
                text = "«$f»",
                color = TextDim,
                style = MaterialTheme.typography.bodyMedium,
                textAlign = TextAlign.Center,
                modifier = Modifier.padding(vertical = 4.dp)
            )
        }
        Spacer(Modifier.height(16.dp))
        Caption("Эта карточка без шкалы — просто отвечайте вслух.")
    }
}

@Composable
private fun CardInput() {
    val card = Game.card ?: return
    Column(
        horizontalAlignment = Alignment.CenterHorizontally,
        modifier = Modifier
            .fillMaxWidth()
            .verticalScroll(rememberScrollState())
            .pointerInput(Unit) {
                detectTapGestures(onLongPress = { Game.openCandle() })
            }
    ) {
        Caption("ИГРОК ${Game.currentPlayer} · ПРОЧИТАЙТЕ ВСЛУХ")
        Spacer(Modifier.height(16.dp))
        Text(
            text = card.text,
            style = MaterialTheme.typography.headlineMedium,
            color = TextMain,
            textAlign = TextAlign.Center
        )
        Spacer(Modifier.height(28.dp))
        Row(verticalAlignment = Alignment.CenterVertically) {
            RoundStep("−") { Game.draft = (Game.draft - 1).coerceAtLeast(0) }
            Text(
                text = "${Game.draft}",
                fontSize = 64.sp,
                color = Accent,
                fontWeight = FontWeight.Medium,
                textAlign = TextAlign.Center,
                modifier = Modifier.width(96.dp)
            )
            RoundStep("+") { Game.draft = (Game.draft + 1).coerceAtMost(10) }
        }
        Spacer(Modifier.height(20.dp))
        LevelSlider(
            value = Game.draft,
            onValue = { Game.draft = it }
        )
        if (card.poles.size == 2) {
            Row(
                Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween
            ) {
                Caption(card.poles[0])
                Caption(card.poles[1])
            }
        }
        Spacer(Modifier.height(12.dp))
        Caption("Потяните ползунок, нажмите на шкалу или используйте − и +")
    }
}

@Composable
private fun LevelSlider(
    value: Int,
    onValue: (Int) -> Unit,
    modifier: Modifier = Modifier
) {
    Box(
        modifier = modifier
            .fillMaxWidth()
            .height(72.dp)
            .pointerInput(Unit) {
                detectTapGestures { offset -> onValue(valueFromX(offset.x, size.width)) }
            }
            .pointerInput(Unit) {
                detectHorizontalDragGestures(
                    onDragStart = { offset -> onValue(valueFromX(offset.x, size.width)) },
                    onHorizontalDrag = { change, _ ->
                        onValue(valueFromX(change.position.x, size.width))
                    }
                )
            }
    ) {
        Canvas(Modifier.fillMaxSize()) {
            val cy = size.height / 2f
            val trackH = 10.dp.toPx()
            val corner = CornerRadius(trackH / 2f)
            val thumbR = 18.dp.toPx()
            val inset = thumbR
            val usable = (size.width - inset * 2).coerceAtLeast(1f)

            drawRoundRect(
                color = SurfaceHi,
                topLeft = Offset(inset, cy - trackH / 2f),
                size = Size(usable, trackH),
                cornerRadius = corner
            )
            val fraction = value / 10f
            drawRoundRect(
                color = Accent,
                topLeft = Offset(inset, cy - trackH / 2f),
                size = Size((usable * fraction).coerceAtLeast(0f), trackH),
                cornerRadius = corner
            )
            for (i in 1..9) {
                val x = inset + usable * (i / 10f)
                drawCircle(
                    color = Bg,
                    radius = 1.6.dp.toPx(),
                    center = Offset(x, cy)
                )
            }
            val tx = inset + usable * fraction
            drawCircle(color = Accent, radius = thumbR, center = Offset(tx, cy))
            drawCircle(color = Bg, radius = 6.dp.toPx(), center = Offset(tx, cy))
        }
    }
}

private fun valueFromX(x: Float, width: Int): Int {
    if (width <= 0) return 5
    val insetPx = width * 0.18f
    val usable = width - insetPx * 2
    val f = ((x - insetPx) / usable).coerceIn(0f, 1f)
    return Math.round(f * 10f)
}

@Composable
private fun PassScreen() {
    Column(horizontalAlignment = Alignment.CenterHorizontally) {
        Caption("ПЕРЕДАЙТЕ ТЕЛЕФОН")
        Spacer(Modifier.height(16.dp))
        Text(
            text = "Игроку ${Game.currentPlayer}",
            style = MaterialTheme.typography.displayLarge,
            color = TextMain
        )
        Spacer(Modifier.height(12.dp))
        Caption("Номера по часовой стрелке от того, кто держит телефон")
    }
}

@Composable
private fun RevealScreen() {
    val values = Game.answers.values.toList()
    val card = Game.card ?: return
    Column(horizontalAlignment = Alignment.CenterHorizontally) {
        Caption("РАЗЛОМ")
        Spacer(Modifier.height(4.dp))
        Caption("Покажите экран остальным")
        Spacer(Modifier.height(10.dp))
        Text(
            text = card.text,
            style = MaterialTheme.typography.titleLarge,
            color = TextMain,
            textAlign = TextAlign.Center
        )
        Spacer(Modifier.height(16.dp))
        if (card.poles.size == 2) {
            Row(
                Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween
            ) {
                Text(card.poles[0], color = TextDim, style = MaterialTheme.typography.bodyMedium)
                Text(card.poles[1], color = TextDim, style = MaterialTheme.typography.bodyMedium)
            }
        }
        Spacer(Modifier.height(24.dp))
        Histogram(values)
        Spacer(Modifier.height(24.dp))
        Extremes(values)
        Spacer(Modifier.height(24.dp))
        card.followups.forEach { f ->
            Text(
                text = "«$f»",
                color = TextDim,
                style = MaterialTheme.typography.bodyMedium,
                textAlign = TextAlign.Center,
                modifier = Modifier.padding(vertical = 4.dp)
            )
        }
    }
}

@Composable
private fun Histogram(values: List<Int>) {
    if (values.isEmpty()) return
    val minV = values.minOrNull() ?: 0
    val maxV = values.maxOrNull() ?: 0
    Row(
        modifier = Modifier.fillMaxWidth(),
        horizontalArrangement = Arrangement.SpaceEvenly,
        verticalAlignment = Alignment.Bottom
    ) {
        for (v in 0..10) {
            val count = values.count { it == v }
            val isEdge = count > 0 && (v == minV || v == maxV)
            Column(horizontalAlignment = Alignment.CenterHorizontally) {
                Text(
                    text = if (count > 0) "$count" else "",
                    color = TextDim,
                    style = MaterialTheme.typography.labelSmall
                )
                Spacer(Modifier.height(4.dp))
                Box(
                    Modifier
                        .width(14.dp)
                        .height(((6 + count * 10).dp).coerceAtMost(70.dp))
                        .clip(RoundedCornerShape(4.dp))
                        .background(if (isEdge) Accent else SurfaceHi)
                )
                Spacer(Modifier.height(4.dp))
                Text("$v", color = TextDim, style = MaterialTheme.typography.labelSmall)
            }
        }
    }
}

@Composable
private fun Extremes(values: List<Int>) {
    if (values.isEmpty()) return
    val minV = values.minOrNull() ?: 0
    val maxV = values.maxOrNull() ?: 0
    val playersMin = Game.answers.filterValues { it == minV }.keys.sorted()
    val playersMax = Game.answers.filterValues { it == maxV }.keys.sorted()
    val text = when {
        minV == maxV -> "Все на $minV"
        else -> {
            val a = playersMin.joinToString(", ") { "Игрок $it" }
            val b = playersMax.joinToString(", ") { "Игрок $it" }
            "Крайние: $a ($minV) и $b ($maxV)"
        }
    }
    Text(
        text = text,
        color = TextMain,
        style = MaterialTheme.typography.bodyLarge,
        textAlign = TextAlign.Center
    )
}

@Composable
private fun TimerBar() {
    val done = Game.timerLeft <= 0
    Row(
        modifier = Modifier
            .fillMaxWidth()
            .padding(vertical = 4.dp),
        verticalAlignment = Alignment.CenterVertically
    ) {
        MiniStep("−") { Game.setTimerLength(Game.timerMinutes - 1) }
        Text(
            "${Game.timerMinutes} мин",
            color = TextDim,
            style = MaterialTheme.typography.labelSmall,
            textAlign = TextAlign.Center,
            modifier = Modifier.width(58.dp)
        )
        MiniStep("+") { Game.setTimerLength(Game.timerMinutes + 1) }

        Spacer(Modifier.weight(1f))

        Text(
            text = Game.timerText(),
            color = if (done) Accent else TextMain,
            fontSize = 26.sp,
            fontWeight = FontWeight.Medium
        )
        TextButton(onClick = { Game.toggleTimer() }) {
            Text(
                if (Game.timerRunning) "II" else "▶",
                color = Accent,
                fontSize = 20.sp,
                fontWeight = FontWeight.Medium
            )
        }
        TextButton(onClick = { Game.resetTimer() }) {
            Text("↺", color = TextDim, fontSize = 22.sp)
        }
    }
}

@Composable
private fun BottomControls() {
    Column(Modifier.fillMaxWidth()) {
        when (Game.step) {
            Step.INTRO -> PrimaryButton("Передать Игроку 1") { Game.startAnswering() }
            Step.INPUT -> PrimaryButton("Готово") { Game.commit(Game.draft) }
            Step.PASS -> PrimaryButton("Я Игрок ${Game.currentPlayer}") {
                Game.startAnswering()
            }
            Step.REVEAL, Step.READING -> PrimaryButton("Дальше") { Game.advance() }
        }

        val firstLook = Game.step == Step.INPUT && Game.asked == 0
        when {
            firstLook || Game.step == Step.READING -> {
                Spacer(Modifier.height(8.dp))
                GhostButton("Пропустить вопрос") { Game.skip() }
            }
            Game.step == Step.REVEAL -> {
                Spacer(Modifier.height(4.dp))
                TextButton(
                    onClick = { Game.skip() },
                    modifier = Modifier.fillMaxWidth()
                ) { Text("Пропустить", color = TextDim, style = MaterialTheme.typography.labelSmall) }
            }
        }
    }
}

@Composable
private fun CandleOverlay() {
    Box(
        modifier = Modifier
            .fillMaxSize()
            .background(Color.Black)
            .pointerInput(Unit) { detectTapGestures(onTap = { Game.closeCandle() }) },
        contentAlignment = Alignment.Center
    ) {
        Box(
            modifier = Modifier
                .size(260.dp)
                .background(
                    Brush.radialGradient(
                        colors = listOf(
                            Color(0xFFE8A33D).copy(alpha = 0.55f),
                            Color(0xFFE8A33D).copy(alpha = 0.12f),
                            Color.Transparent
                        )
                    ),
                    CircleShape
                )
        )
    }
}
