package ru.gradus.party.ui

import android.content.Intent
import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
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
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.Checkbox
import androidx.compose.material3.CheckboxDefaults
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Switch
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.alpha
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import ru.gradus.party.data.Deck
import ru.gradus.party.data.Prefs
import ru.gradus.party.data.ThemeInfo
import ru.gradus.party.game.Game
import ru.gradus.party.game.Mode
import ru.gradus.party.ui.theme.Accent
import ru.gradus.party.ui.theme.Bg
import ru.gradus.party.ui.theme.SurfaceDark
import ru.gradus.party.ui.theme.SurfaceHi
import ru.gradus.party.ui.theme.TextDim
import ru.gradus.party.ui.theme.TextMain

@Composable
fun HomeScreen() {
    val ctx = LocalContext.current
    var age by remember { mutableStateOf(Prefs.ageConfirmed(ctx)) }

    Column(
        modifier = Modifier
            .fillMaxSize()
            .background(Bg)
            .systemBarsPadding()
            .padding(horizontal = 20.dp, vertical = 12.dp)
    ) {
        Row(
            modifier = Modifier.fillMaxWidth(),
            verticalAlignment = Alignment.CenterVertically
        ) {
            PlayersChip(enabled = age)
            Spacer(Modifier.weight(1f))
            TextButton(enabled = age, onClick = { Game.toThemes() }) {
                Text(
                    "Темы",
                    color = if (age) TextDim else TextDim.copy(alpha = 0.35f),
                    style = MaterialTheme.typography.labelLarge
                )
            }
        }

        Spacer(Modifier.weight(1f))

        Text(
            text = "ГРАДУС",
            fontSize = 40.sp,
            fontWeight = FontWeight.Medium,
            color = TextMain
        )
        Spacer(Modifier.height(6.dp))
        Text(
            text = "Разговорная игра для одного телефона в руках",
            style = MaterialTheme.typography.bodyMedium,
            color = TextDim
        )

        Spacer(Modifier.height(28.dp))

        ModeTile(
            title = "ВЕЧЕР",
            note = "90 минут, четыре фазы",
            badge = "рекомендован",
            enabled = age
        ) { Game.start(Mode.EVENING) }
        Spacer(Modifier.height(10.dp))
        ModeTile(
            title = "ШКАЛА",
            note = "Только вопросы с ползунком",
            enabled = age
        ) { Game.start(Mode.SCALE) }
        Spacer(Modifier.height(10.dp))
        ModeTile(
            title = "КРУГ",
            note = "Вопросы вслух, по очереди",
            enabled = age
        ) { Game.start(Mode.CIRCLE) }

        Spacer(Modifier.weight(1f))

        Row(
            modifier = Modifier
                .fillMaxWidth()
                .clickable {
                    age = !age
                    Prefs.setAgeConfirmed(ctx, age)
                },
            verticalAlignment = Alignment.CenterVertically
        ) {
            Checkbox(
                checked = age,
                onCheckedChange = null,
                colors = CheckboxDefaults.colors(
                    checkedColor = Accent,
                    uncheckedColor = TextDim,
                    checkmarkColor = Bg
                )
            )
            Text(
                text = "Мне 18 или больше",
                color = if (age) TextMain else TextDim,
                style = MaterialTheme.typography.bodyLarge
            )
        }
        Text(
            text = "Здесь говорят о смерти, теле, измене и насилии. Вопросы бывают неприятными: " +
                "любой может пасовать, любую карточку можно скрыть. Приложение работает " +
                "без интернета и ничего о вас не собирает.",
            style = MaterialTheme.typography.labelSmall,
            color = TextDim,
            modifier = Modifier.padding(start = 4.dp, end = 4.dp, bottom = 8.dp)
        )
    }

    if (Game.noCards) {
        AlertDialog(
            onDismissRequest = { Game.noCards = false },
            title = { Text("Нет активных карточек") },
            text = { Text(Game.noCardsMsg.ifBlank { "Все темы или вопросы выключены. Включите хотя бы одну галку в разделе «Темы»." }) },
            confirmButton = {
                TextButton(onClick = {
                    Game.noCards = false
                    Game.toThemes()
                }) { Text("Открыть темы", color = Accent) }
            },
            dismissButton = {
                TextButton(onClick = { Game.noCards = false }) { Text("Понятно", color = TextDim) }
            },
            containerColor = SurfaceDark
        )
    }
}

@Composable
private fun PlayersChip(enabled: Boolean) {
    Row(
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.spacedBy(4.dp),
        modifier = Modifier.alpha(if (enabled) 1f else 0.35f)
    ) {
        MiniStep("−", enabled) { if (Game.players > 2) Game.players-- }
        Text(
            text = "${Game.players}",
            color = TextMain,
            style = MaterialTheme.typography.titleLarge,
            modifier = Modifier.width(28.dp),
            textAlign = TextAlign.Center
        )
        MiniStep("+", enabled) { if (Game.players < 12) Game.players++ }
        Spacer(Modifier.width(4.dp))
        Text("игроков", color = TextDim, style = MaterialTheme.typography.labelSmall)
    }
}

@Composable
fun MiniStep(text: String, enabled: Boolean = true, onClick: () -> Unit) {
    Box(
        modifier = Modifier
            .size(36.dp)
            .background(SurfaceHi, CircleShape)
            .clickable(enabled = enabled) { onClick() },
        contentAlignment = Alignment.Center
    ) {
        Text(text, color = TextMain, fontSize = 18.sp)
    }
}

@Composable
fun RoundStep(text: String, onClick: () -> Unit) {
    Box(
        modifier = Modifier
            .size(52.dp)
            .background(SurfaceHi, CircleShape)
            .clickable { onClick() },
        contentAlignment = Alignment.Center
    ) {
        Text(text, color = TextMain, fontSize = 24.sp)
    }
}

@Composable
private fun ModeTile(
    title: String,
    note: String,
    badge: String? = null,
    enabled: Boolean,
    onClick: () -> Unit
) {
    Card(
        modifier = Modifier
            .fillMaxWidth()
            .alpha(if (enabled) 1f else 0.35f)
            .clickable(enabled = enabled) { onClick() },
        shape = RoundedCornerShape(18.dp),
        colors = CardDefaults.cardColors(containerColor = SurfaceDark),
        border = BorderStroke(1.dp, SurfaceHi)
    ) {
        Row(
            Modifier.padding(horizontal = 16.dp, vertical = 14.dp),
            verticalAlignment = Alignment.CenterVertically
        ) {
            Column(Modifier.weight(1f)) {
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Text(title, color = TextMain, style = MaterialTheme.typography.titleLarge)
                    if (badge != null) {
                        Spacer(Modifier.width(8.dp))
                        Text(badge, color = Accent, style = MaterialTheme.typography.labelSmall)
                    }
                }
                Spacer(Modifier.height(2.dp))
                Text(note, color = TextDim, style = MaterialTheme.typography.labelSmall)
            }
            Text("›", color = TextDim, fontSize = 24.sp)
        }
    }
}

@Composable
fun ThemesScreen() {
    val ctx = LocalContext.current
    var refresh by remember { mutableStateOf(0) }
    val themes = remember(refresh) { Deck.themes(ctx) }
    var dark by remember { mutableStateOf(Game.dark) }
    var confirmDark by remember { mutableStateOf(false) }
    var detail by remember { mutableStateOf<ThemeInfo?>(null) }

    val opened = detail
    if (opened != null) {
        ThemeDetailScreen(
            theme = opened,
            onBack = {
                detail = null
                refresh++
            }
        )
        return
    }

    Column(
        modifier = Modifier
            .fillMaxSize()
            .background(Bg)
            .systemBarsPadding()
            .padding(horizontal = 20.dp, vertical = 12.dp)
    ) {
        Row(
            modifier = Modifier.fillMaxWidth(),
            verticalAlignment = Alignment.CenterVertically
        ) {
            TextButton(onClick = { Game.toHome() }) {
                Text("‹", color = TextDim, fontSize = 26.sp)
            }
            Text(
                "Темы",
                color = TextMain,
                style = MaterialTheme.typography.headlineMedium,
                modifier = Modifier.weight(1f)
            )
        }

        Row(
            modifier = Modifier.fillMaxWidth().padding(vertical = 8.dp),
            verticalAlignment = Alignment.CenterVertically
        ) {
            Column(Modifier.weight(1f)) {
                Text("Тяжёлые вопросы", color = TextMain, style = MaterialTheme.typography.bodyLarge)
                Text(
                    "Смерть, насилие, близость",
                    color = TextDim,
                    style = MaterialTheme.typography.labelSmall
                )
            }
            Switch(
                checked = dark,
                onCheckedChange = { if (it) confirmDark = true else { dark = false; Game.setDark(ctx, false) } }
            )
        }

        LazyColumn(Modifier.weight(1f)) {
            items(themes) { t ->
                ThemeRow(
                    theme = t,
                    onToggle = { on ->
                        Deck.setThemeEnabled(ctx, t.id, on)
                        refresh++
                    },
                    onClick = { detail = t }
                )
            }
            item {
                Spacer(Modifier.height(12.dp))
                Text(
                    "Галки запоминаются: в следующий запуск темы и вопросы останутся в том же состоянии",
                    color = TextDim,
                    style = MaterialTheme.typography.labelSmall
                )
            }
        }
    }

    if (confirmDark) {
        AlertDialog(
            onDismissRequest = { confirmDark = false },
            title = { Text("Тяжёлые вопросы") },
            text = { Text("Там вопросы про смерть, насилие, измену и тело. Кто-то за столом может быть не готов.") },
            confirmButton = {
                TextButton(onClick = {
                    dark = true
                    Game.setDark(ctx, true)
                    confirmDark = false
                }) { Text("Включить", color = Accent) }
            },
            dismissButton = {
                TextButton(onClick = { confirmDark = false }) { Text("Не сейчас", color = TextDim) }
            },
            containerColor = SurfaceDark
        )
    }
}

@Composable
private fun ThemeRow(theme: ThemeInfo, onToggle: (Boolean) -> Unit, onClick: () -> Unit) {
    Row(
        modifier = Modifier
            .fillMaxWidth()
            .clickable { onClick() }
            .padding(vertical = 4.dp),
        verticalAlignment = Alignment.CenterVertically
    ) {
        Checkbox(
            checked = theme.enabled,
            onCheckedChange = { onToggle(it) },
            colors = CheckboxDefaults.colors(
                checkedColor = Accent,
                uncheckedColor = TextDim,
                checkmarkColor = Bg
            )
        )
        Column(Modifier.weight(1f)) {
            Text(
                theme.title,
                color = if (theme.enabled) TextMain else TextDim,
                style = MaterialTheme.typography.bodyLarge
            )
            if (theme.custom) {
                Text("своя", color = Accent, style = MaterialTheme.typography.labelSmall)
            }
        }
        Text("${theme.cards}", color = TextDim, style = MaterialTheme.typography.labelSmall)
        Spacer(Modifier.width(10.dp))
        Text("›", color = TextDim, fontSize = 20.sp)
    }
}

@Composable
private fun ThemeDetailScreen(theme: ThemeInfo, onBack: () -> Unit) {
    val ctx = LocalContext.current
    var refresh by remember { mutableStateOf(0) }
    var showAdd by remember { mutableStateOf(false) }
    val cards = remember(theme.id, refresh) { Deck.cardsOf(ctx, theme.id) }
    val onCount = cards.count { it.enabled }
    val isCustom = theme.id == Deck.CUSTOM_THEME

    Column(
        modifier = Modifier
            .fillMaxSize()
            .background(Bg)
            .systemBarsPadding()
            .padding(horizontal = 16.dp, vertical = 12.dp)
    ) {
        Row(
            modifier = Modifier.fillMaxWidth(),
            verticalAlignment = Alignment.CenterVertically
        ) {
            TextButton(onClick = onBack) { Text("‹", color = TextDim, fontSize = 26.sp) }
            Text(
                theme.title,
                color = TextMain,
                style = MaterialTheme.typography.titleLarge,
                modifier = Modifier.weight(1f)
            )
            if (isCustom) {
                TextButton(onClick = { showAdd = true }) {
                    Text("+ карточка", color = Accent, style = MaterialTheme.typography.labelSmall)
                }
            }
        }
        Text(
            "включено $onCount из ${cards.size}",
            color = TextDim,
            style = MaterialTheme.typography.labelSmall,
            modifier = Modifier.padding(start = 12.dp, bottom = 6.dp)
        )
        if (isCustom) {
            Text(
                "Уровень задаёт фазу: 0–2 разогрев, 3–6 холивар, 7–9 личное, 10 на посошок",
                color = TextDim,
                style = MaterialTheme.typography.labelSmall,
                modifier = Modifier.padding(start = 12.dp, end = 8.dp, bottom = 8.dp)
            )
        }
        if (!theme.enabled) {
            Text(
                "Тема выключена целиком — карточки не участвуют, пока не включите её в списке",
                color = TextDim,
                style = MaterialTheme.typography.labelSmall,
                modifier = Modifier.padding(start = 12.dp, bottom = 8.dp)
            )
        }
        if (isCustom && cards.isEmpty()) {
            Text(
                "Пока пусто. Добавьте первую карточку кнопкой сверху.",
                color = TextDim,
                style = MaterialTheme.typography.bodyMedium,
                modifier = Modifier.padding(start = 12.dp, top = 8.dp)
            )
        }
        LazyColumn(Modifier.weight(1f)) {
            items(cards) { c ->
                Row(
                    modifier = Modifier
                        .fillMaxWidth()
                        .clickable {
                            Deck.setCardEnabled(ctx, c.id, !c.enabled)
                            refresh++
                        }
                        .padding(vertical = 4.dp),
                    verticalAlignment = Alignment.CenterVertically
                ) {
                    Checkbox(
                        checked = c.enabled,
                        onCheckedChange = {
                            Deck.setCardEnabled(ctx, c.id, it)
                            refresh++
                        },
                        colors = CheckboxDefaults.colors(
                            checkedColor = Accent,
                            uncheckedColor = TextDim,
                            checkmarkColor = Bg
                        )
                    )
                    Column(Modifier.weight(1f)) {
                        Text(
                            c.text,
                            color = if (c.enabled) TextMain else TextDim,
                            style = MaterialTheme.typography.bodyLarge
                        )
                        if (isCustom) {
                            Row(verticalAlignment = Alignment.CenterVertically) {
                                MiniStep("−", c.enabled) {
                                    Deck.setCustomCardTemp(ctx, c.id, c.temp - 1)
                                    refresh++
                                }
                                Text(
                                    "${c.temp}",
                                    color = if (c.enabled) Accent else TextDim,
                                    style = MaterialTheme.typography.bodyLarge,
                                    textAlign = TextAlign.Center,
                                    modifier = Modifier.width(32.dp)
                                )
                                MiniStep("+", c.enabled) {
                                    Deck.setCustomCardTemp(ctx, c.id, c.temp + 1)
                                    refresh++
                                }
                                Spacer(Modifier.width(8.dp))
                                Text(
                                    levelHint(c.temp),
                                    color = TextDim,
                                    style = MaterialTheme.typography.labelSmall
                                )
                            }
                        }
                    }
                }
            }
        }
    }

    if (showAdd) {
        AddCardDialog(
            onDismiss = { showAdd = false },
            onSave = { text, temp ->
                Deck.addCustomCard(ctx, text, temp)
                showAdd = false
                refresh++
            }
        )
    }
}

private fun levelHint(temp: Int): String = when {
    temp <= 2 -> "разогрев"
    temp <= 6 -> "холивар"
    temp <= 9 -> "личное"
    else -> "на посошок"
}

@Composable
private fun AddCardDialog(onDismiss: () -> Unit, onSave: (String, Int) -> Unit) {
    var text by remember { mutableStateOf("") }
    var temp by remember { mutableStateOf(5) }

    AlertDialog(
        onDismissRequest = onDismiss,
        title = { Text("Новая карточка") },
        text = {
            Column {
                OutlinedTextField(
                    value = text,
                    onValueChange = { text = it },
                    label = { Text("Вопрос") },
                    modifier = Modifier.fillMaxWidth()
                )
                Spacer(Modifier.height(12.dp))
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Text(
                        "Уровень",
                        color = TextDim,
                        style = MaterialTheme.typography.bodyMedium,
                        modifier = Modifier.weight(1f)
                    )
                    MiniStep("−") { if (temp > 0) temp-- }
                    Text(
                        "$temp",
                        color = Accent,
                        style = MaterialTheme.typography.titleLarge,
                        textAlign = TextAlign.Center,
                        modifier = Modifier.width(40.dp)
                    )
                    MiniStep("+") { if (temp < 10) temp++ }
                }
                Spacer(Modifier.height(6.dp))
                Text(
                    "Появится в фазе «${levelHint(temp)}»",
                    color = TextDim,
                    style = MaterialTheme.typography.labelSmall
                )
            }
        },
        confirmButton = {
            TextButton(
                enabled = text.isNotBlank(),
                onClick = { onSave(text.trim(), temp) }
            ) { Text("Добавить", color = Accent) }
        },
        dismissButton = {
            TextButton(onClick = onDismiss) { Text("Отмена", color = TextDim) }
        },
        containerColor = SurfaceDark
    )
}

@Composable
fun PhaseScreen() {
    val i = Game.phaseIndex
    Screen {
        Caption("ФАЗА ${i + 1} ИЗ ${Game.phaseNames.size}")
        Spacer(Modifier.height(8.dp))
        Text(
            text = Game.phaseNames[i].uppercase(),
            style = MaterialTheme.typography.displayLarge,
            color = TextMain
        )
        Spacer(Modifier.height(8.dp))
        Caption("градус ${Game.phaseTemps[i]}")
        Spacer(Modifier.height(24.dp))
        Text(
            text = Game.phaseNotes[i],
            style = MaterialTheme.typography.bodyLarge,
            color = TextDim,
            textAlign = TextAlign.Center
        )
        Spacer(Modifier.height(56.dp))
        PrimaryButton("Начать") { Game.beginPhase() }
    }
}

@Composable
fun FinalScreen() {
    val ctx = LocalContext.current
    val split = Game.mostSplit()
    val united = Game.mostUnited()
    Screen {
        Text(
            text = "ВЕЧЕР ЗАКОНЧЕН",
            style = MaterialTheme.typography.headlineMedium,
            color = TextMain
        )
        Spacer(Modifier.height(12.dp))
        Text(
            text = Game.formatAvg(Game.avgTemp()),
            fontSize = 56.sp,
            color = Accent,
            fontWeight = FontWeight.Medium
        )
        Caption("${Game.cardsWord(Game.results.size)} · ${Game.peopleWord(Game.players)}")
        Spacer(Modifier.height(32.dp))
        if (split != null) {
            StatBlock("САМЫЙ СПОРНЫЙ ВОПРОС", split.first.card.text, "разлом ${split.second}")
        }
        if (united != null && united.first.card.id != split?.first?.card?.id) {
            StatBlock("САМЫЙ ДРУЖНЫЙ ВОПРОС", united.first.card.text, "разлом ${united.second}")
        }
        Spacer(Modifier.height(24.dp))
        val curve = Game.phaseCurve().filter { !it.isNaN() }
        if (curve.size > 1) {
            Caption("КАК МЕНЯЛСЯ ВЕЧЕР")
            Spacer(Modifier.height(6.dp))
            Text(
                text = curve.joinToString("  →  ") { Game.formatAvg(it) },
                color = TextDim,
                style = MaterialTheme.typography.bodyLarge,
                textAlign = TextAlign.Center
            )
        }
        Spacer(Modifier.height(40.dp))
        PrimaryButton("Поделиться") {
            val text = buildString {
                append("Градус вечера: ${Game.formatAvg(Game.avgTemp())}\n")
                append("${Game.cardsWord(Game.results.size)}, ${Game.peopleWord(Game.players)}\n")
                split?.let { append("\nСамый спорный вопрос:\n«${it.first.card.text}»\n") }
            }
            val send = Intent(Intent.ACTION_SEND).apply {
                type = "text/plain"
                putExtra(Intent.EXTRA_TEXT, text)
            }
            ctx.startActivity(Intent.createChooser(send, "Поделиться"))
        }
        GhostButton("Домой") { Game.toHome() }
    }
}

@Composable
fun StatBlock(label: String, question: String, value: String) {
    Column(Modifier.fillMaxWidth().padding(vertical = 8.dp)) {
        Caption(label)
        Spacer(Modifier.height(4.dp))
        Text(question, color = TextMain, style = MaterialTheme.typography.bodyLarge)
        Text(value, color = TextDim, style = MaterialTheme.typography.labelSmall)
    }
}
