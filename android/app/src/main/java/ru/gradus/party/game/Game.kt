package ru.gradus.party.game

import android.content.Context
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateListOf
import androidx.compose.runtime.mutableStateMapOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue
import ru.gradus.party.data.CardData
import ru.gradus.party.data.Deck
import ru.gradus.party.data.Prefs

enum class Stage { HOME, THEMES, PHASE, PLAY, FINAL }

enum class Mode(val title: String, val note: String) {
    EVENING("Вечер", "90 минут, четыре фазы"),
    SCALE("Шкала", "Только вопросы со шкалой"),
    CIRCLE("Круг", "Вопросы вслух, по очереди")
}

enum class Step { INTRO, INPUT, PASS, REVEAL, READING }

data class CardResult(val card: CardData, val values: List<Int>, val phase: Int)

object Game {

    private var ctx: Context? = null
    private var all: List<CardData> = emptyList()
    private var phases: List<List<CardData>> = emptyList()

    var stage by mutableStateOf(Stage.HOME)
        private set
    var players by mutableStateOf(4)
    var composition by mutableStateOf("Друзья")
    var mode by mutableStateOf(Mode.EVENING)
    var dark by mutableStateOf(false)
        private set
    var step by mutableStateOf(Step.INTRO)
        private set
    var phaseIndex by mutableStateOf(0)
        private set
    var index by mutableStateOf(0)
        private set
    var currentPlayer by mutableStateOf(1)
        private set
    var startIndex by mutableStateOf(1)
        private set
    var asked by mutableStateOf(0)
        private set
    var draft by mutableStateOf(5)
    var answers = mutableStateMapOf<Int, Int>()
    var results = mutableStateListOf<CardResult>()
    var lastSkipped by mutableStateOf<CardData?>(null)
    var candle by mutableStateOf(false)
    var noCards by mutableStateOf(false)
    var noCardsMsg by mutableStateOf("")
    var timerMinutes by mutableStateOf(2)
    var timerLeft by mutableStateOf(120)
    var timerRunning by mutableStateOf(false)

    val phaseNames = listOf("Разогрев", "Холивар", "Личное", "На посошок")
    val phaseNotes = listOf(
        "Вопросы лёгкие. Смысл — чтобы все заговорили.",
        "Вопросы станут острее, ответы скрытыми.",
        "Теперь про личное. Отвечать вслух.",
        "Одна тёплая карточка на выход."
    )

    /** Градус фазы считаем по факту: какие карточки реально в неё попали. */
    var phaseTemps by mutableStateOf(listOf("0–2", "3–6", "6–9", "8–10"))
        private set

    private val designedTemps = listOf(0..2, 3..6, 6..9, 8..10)
    private val designedLabels = listOf("0–2", "3–6", "6–9", "8–10")

    /**
     * Если карточки фазы укладываются в задуманный диапазон — показываем его.
     * Если нет (например, тёмные вопросы выключены и «На посошок» набралась
     * чем попало) — показываем реальный разброс температур.
     */
    private fun tempLabel(i: Int, cards: List<CardData>): String {
        if (cards.isEmpty()) return "—"
        val lo = cards.minOf { it.temp }
        val hi = cards.maxOf { it.temp }
        val actual = if (lo == hi) "$hi" else "$lo–$hi"
        val designed = designedTemps.getOrNull(i)
        return if (designed != null && cards.all { it.temp in designed }) {
            designedLabels.getOrNull(i) ?: actual
        } else {
            actual
        }
    }

    val queue: List<CardData> get() = phases.getOrElse(phaseIndex) { emptyList() }
    val card: CardData? get() = queue.getOrNull(index)
    val phaseProgress: Int get() = if (queue.isEmpty()) 0 else index + 1
    val phaseSize: Int get() = queue.size

    fun init(c: Context) {
        ctx = c.applicationContext
        all = Deck.load(c)
        dark = Prefs.darkRoom(c)
        timerMinutes = Prefs.timerMinutes(c).coerceIn(1, 15)
        timerLeft = timerMinutes * 60
        TimerSound.init(c)
        stage = Stage.HOME
    }

    fun setTimerLength(m: Int) {
        val v = m.coerceIn(1, 15)
        timerMinutes = v
        timerLeft = v * 60
        timerRunning = false
        ctx?.let { Prefs.setTimerMinutes(it, v) }
    }

    fun toggleTimer() {
        if (timerRunning) {
            timerRunning = false
        } else {
            if (timerLeft <= 0) timerLeft = timerMinutes * 60
            timerRunning = true
        }
    }

    fun resetTimer() {
        timerRunning = false
        timerLeft = timerMinutes * 60
    }

    fun tickTimer() {
        if (timerLeft > 0) {
            timerLeft--
            if (timerLeft == 0) {
                timerRunning = false
                TimerSound.play()
            }
        } else {
            timerRunning = false
        }
    }

    fun timerText(): String {
        val s = timerLeft.coerceAtLeast(0)
        return "%d:%02d".format(s / 60, s % 60)
    }

    fun toThemes() {
        stage = Stage.THEMES
    }

    fun setDark(c: Context, v: Boolean) {
        dark = v
        Prefs.setDarkRoom(c, v)
    }

    fun start(m: Mode) {
        mode = m
        startSession()
    }

    private fun startSession() {
        val c = ctx ?: return
        all = Deck.load(c)
        results.clear()
        answers.clear()
        index = 0
        phaseIndex = 0
        lastSkipped = null
        startIndex = 1
        asked = 0

        val blocked = Prefs.blocked(c)
        val pool = all
            .filter { (dark || it.risk != "dark") && it.id !in blocked }
            .shuffled()
            .toMutableList()

        if (pool.isEmpty()) {
            noCardsMsg = "Все темы или вопросы выключены. Включите хотя бы одну галку в разделе «Темы»."
            noCards = true
            stage = Stage.HOME
            return
        }

        val modePool = when (mode) {
            Mode.SCALE -> pool.filter { it.isScale }
            Mode.CIRCLE -> pool.filter { !it.isScale }
            Mode.EVENING -> pool
        }

        if (modePool.isEmpty()) {
            noCardsMsg = when (mode) {
                Mode.SCALE -> "Среди включённых тем нет вопросов со шкалой. Включите другие темы или выберите «Круг»."
                Mode.CIRCLE -> "Среди включённых тем нет открытых вопросов. Включите другие темы или выберите «Шкалу»."
                else -> "Нет подходящих карточек."
            }
            noCards = true
            stage = Stage.HOME
            return
        }

        phases = if (mode == Mode.EVENING) buildPhases(modePool.toMutableList()) else listOf(modePool)
        phaseTemps = phases.mapIndexed { i, cards -> tempLabel(i, cards) }

        if (mode == Mode.EVENING) {
            stage = Stage.PHASE
        } else {
            stage = Stage.PLAY
            beginCard()
        }
    }

    private fun buildPhases(pool: MutableList<CardData>): List<List<CardData>> {
        fun take(n: Int, pred: (CardData) -> Boolean): List<CardData> {
            val picked = pool.filter(pred).take(n).toMutableList()
            pool.removeAll(picked)
            if (picked.size < n) {
                val extra = pool.take(n - picked.size)
                pool.removeAll(extra)
                picked.addAll(extra)
            }
            return picked
        }
        return listOf(
            take(5) { it.temp <= 2 },
            take(8) { it.isScale && it.temp in 3..6 },
            take(6) { it.temp >= 6 },
            take(2) { it.temp >= 8 }
        )
    }

    fun beginPhase() {
        index = 0
        stage = Stage.PLAY
        beginCard()
    }

    private fun beginCard() {
        answers.clear()
        currentPlayer = startIndex
        asked = 0
        draft = 5
        resetTimer()
        step = if (card?.isScale == true) Step.INPUT else Step.READING
    }

    fun startAnswering() {
        draft = 5
        step = Step.INPUT
    }

    fun commit(value: Int) {
        answers[currentPlayer] = value
        asked++
        if (asked < players) {
            currentPlayer = if (currentPlayer == players) 1 else currentPlayer + 1
            step = Step.PASS
        } else {
            finishCard()
        }
    }

    private fun finishCard() {
        step = Step.REVEAL
    }

    private var prevStart = 1

    fun advance() {
        card?.let { c ->
            val values = if (step == Step.REVEAL) answers.values.toList() else emptyList()
            results.add(CardResult(c, values, phaseIndex))
        }
        startIndex = currentPlayer
        index++
        if (index >= queue.size) endOfPhase() else beginCard()
    }

    private fun endOfPhase() {
        lastSkipped = null
        if (mode == Mode.EVENING && phaseIndex < phases.size - 1) {
            phaseIndex++
            stage = Stage.PHASE
        } else {
            stage = Stage.FINAL
        }
    }

    fun skip() {
        prevStart = startIndex
        lastSkipped = card
        startIndex = currentPlayer
        index++
        if (index >= queue.size) endOfPhase() else beginCard()
    }

    fun undoSkip() {
        val c = lastSkipped ?: return
        if (stage != Stage.PLAY) return
        lastSkipped = null
        startIndex = prevStart
        if (index > 0) index--
        if (card?.id == c.id) beginCard()
    }

    fun block(ctx: Context) {
        val c = card ?: return
        Prefs.block(ctx, c.id)
        lastSkipped = null
        index++
        if (index >= queue.size) endOfPhase() else beginCard()
    }

    fun stopEvening() {
        card?.let { c ->
            val already = results.any { it.phase == phaseIndex && it.card.id == c.id }
            if (step == Step.REVEAL && !already) {
                results.add(CardResult(c, answers.values.toList(), phaseIndex))
            }
        }
        stage = Stage.FINAL
    }

    fun toHome() {
        stage = Stage.HOME
    }

    fun openCandle() {
        candle = true
    }

    fun closeCandle() {
        candle = false
    }

    // --- итоги ---

    fun avgTemp(): Double {
        if (results.isEmpty()) return Double.NaN
        return results.sumOf { it.card.temp } / results.size.toDouble()
    }

    private fun spreads(): List<Pair<CardResult, Int>> =
        results.filter { it.values.size >= 2 }
            .map { it to (it.values.max() - it.values.min()) }
            .sortedBy { it.second }

    fun mostSplit(): Pair<CardResult, Int>? = spreads().lastOrNull()
    fun mostUnited(): Pair<CardResult, Int>? = spreads().firstOrNull()

    fun phaseCurve(): List<Double> =
        (0 until phases.size).map { p ->
            val items = results.filter { it.phase == p }
            if (items.isEmpty()) Double.NaN else items.sumOf { it.card.temp } / items.size.toDouble()
        }

    fun formatAvg(v: Double): String {
        if (v.isNaN()) return "—"
        val whole = v.toInt()
        val frac = ((v - whole) * 10).toInt()
        return "$whole.$frac°"
    }

    fun cardsWord(n: Int): String {
        val m10 = n % 10
        val m100 = n % 100
        val word = when {
            m10 == 1 && m100 != 11 -> "карточка"
            m10 in 2..4 && m100 !in 12..14 -> "карточки"
            else -> "карточек"
        }
        return "$n $word"
    }

    fun peopleWord(n: Int): String {
        val m10 = n % 10
        val m100 = n % 100
        val word = when {
            m10 == 1 && m100 != 11 -> "человек"
            m10 in 2..4 && m100 !in 12..14 -> "человека"
            else -> "человек"
        }
        return "$n $word"
    }
}
