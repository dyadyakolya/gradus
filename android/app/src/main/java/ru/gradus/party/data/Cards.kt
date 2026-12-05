package ru.gradus.party.data

import android.content.Context
import org.json.JSONArray
import org.json.JSONObject

data class CardData(
    val id: String,
    val theme: String,
    val type: String,
    val text: String,
    val poles: List<String>,
    val temp: Int,
    val kind: String,
    val risk: String,
    val followups: List<String>
) {
    val isScale: Boolean get() = type == "scale"
}

data class ThemeInfo(
    val id: String,
    val title: String,
    val block: String,
    val cards: Int,
    val custom: Boolean,
    val enabled: Boolean
)

data class CardRow(
    val id: String,
    val text: String,
    val enabled: Boolean,
    val temp: Int
)

data class CustomCard(
    val id: String,
    val text: String,
    val temp: Int
)

object Deck {

    const val CUSTOM_THEME = "custom"

    private fun root(ctx: Context): JSONObject =
        JSONObject(ctx.assets.open("cards.json").bufferedReader().use { it.readText() })

    fun themes(ctx: Context): List<ThemeInfo> {
        val off = Prefs.offThemes(ctx)
        val out = ArrayList<ThemeInfo>()
        val ta = root(ctx).getJSONArray("themes")
        for (i in 0 until ta.length()) {
            val o = ta.getJSONObject(i)
            val id = o.getString("id")
            out.add(
                ThemeInfo(
                    id = id,
                    title = o.getString("title"),
                    block = o.optString("block", "A"),
                    cards = o.optInt("cards", 0),
                    custom = false,
                    enabled = id !in off
                )
            )
        }
        out.add(
            ThemeInfo(
                id = CUSTOM_THEME,
                title = "Свои",
                block = "C",
                cards = customCards(ctx).size,
                custom = true,
                enabled = CUSTOM_THEME !in off
            )
        )
        return out
    }

    fun cardsOf(ctx: Context, themeId: String): List<CardRow> {
        val offCards = Prefs.offCards(ctx)
        if (themeId == CUSTOM_THEME) {
            return customCards(ctx).map { CardRow(it.id, it.text, it.id !in offCards, it.temp) }
        }
        val out = ArrayList<CardRow>()
        val ca = root(ctx).getJSONArray("cards")
        for (i in 0 until ca.length()) {
            val o = ca.getJSONObject(i)
            if (o.optString("theme") != themeId) continue
            val id = o.getString("id")
            out.add(CardRow(id, o.getString("text"), id !in offCards, o.optInt("temp", 5)))
        }
        return out
    }

    fun setThemeEnabled(ctx: Context, id: String, enabled: Boolean) {
        val off = Prefs.offThemes(ctx).toMutableSet()
        if (enabled) off.remove(id) else off.add(id)
        Prefs.setOffThemes(ctx, off)
    }

    fun setCardEnabled(ctx: Context, id: String, enabled: Boolean) {
        val off = Prefs.offCards(ctx).toMutableSet()
        if (enabled) off.remove(id) else off.add(id)
        Prefs.setOffCards(ctx, off)
    }

    // --- свои карточки ---

    fun customCards(ctx: Context): List<CustomCard> {
        migrateIfNeeded(ctx)
        val out = ArrayList<CustomCard>()
        try {
            val arr = JSONArray(Prefs.customCards(ctx))
            for (i in 0 until arr.length()) {
                val o = arr.getJSONObject(i)
                out.add(
                    CustomCard(
                        id = o.getString("id"),
                        text = o.getString("text"),
                        temp = o.optInt("temp", 5)
                    )
                )
            }
        } catch (_: Exception) {
        }
        return out
    }

    private fun saveCustomCards(ctx: Context, list: List<CustomCard>) {
        val arr = JSONArray()
        list.forEach { c ->
            val o = JSONObject()
            o.put("id", c.id)
            o.put("text", c.text)
            o.put("temp", c.temp)
            arr.put(o)
        }
        Prefs.setCustomCards(ctx, arr.toString())
    }

    fun addCustomCard(ctx: Context, text: String, temp: Int) {
        val list = customCards(ctx).toMutableList()
        list.add(CustomCard("cc_" + System.currentTimeMillis(), text, temp.coerceIn(0, 10)))
        saveCustomCards(ctx, list)
    }

    fun setCustomCardTemp(ctx: Context, id: String, temp: Int) {
        val list = customCards(ctx).toMutableList()
        val idx = list.indexOfFirst { it.id == id }
        if (idx >= 0) {
            list[idx] = list[idx].copy(temp = temp.coerceIn(0, 10))
            saveCustomCards(ctx, list)
        }
    }

    /** Старый формат «своих тем» превращаем в отдельные карточки с уровнем 5. */
    private fun migrateIfNeeded(ctx: Context) {
        if (Prefs.customCards(ctx) != "[]") return
        val old = Prefs.customThemes(ctx)
        if (old == "[]" || old.isBlank()) return
        val cards = ArrayList<CustomCard>()
        try {
            val arr = JSONArray(old)
            for (i in 0 until arr.length()) {
                val o = arr.getJSONObject(i)
                val qa = o.getJSONArray("questions")
                for (j in 0 until qa.length()) {
                    cards.add(CustomCard("cc_" + System.currentTimeMillis() + "_$j", qa.getString(j), 5))
                }
            }
        } catch (_: Exception) {
        }
        if (cards.isNotEmpty()) {
            saveCustomCards(ctx, cards)
            Prefs.setCustomThemes(ctx, "[]")
        }
    }

    /** Колода для сессии: только включённые темы и карточки. */
    fun load(ctx: Context): List<CardData> {
        val offThemes = Prefs.offThemes(ctx)
        val offCards = Prefs.offCards(ctx)
        val out = ArrayList<CardData>()
        val ca = root(ctx).getJSONArray("cards")
        for (i in 0 until ca.length()) {
            val o = ca.getJSONObject(i)
            val theme = o.optString("theme", "")
            val id = o.getString("id")
            if (theme in offThemes || id in offCards) continue
            val poles = ArrayList<String>()
            o.optJSONArray("poles")?.let { pa -> for (j in 0 until pa.length()) poles.add(pa.getString(j)) }
            val fu = ArrayList<String>()
            o.optJSONArray("followups")?.let { fa -> for (j in 0 until fa.length()) fu.add(fa.getString(j)) }
            out.add(
                CardData(
                    id = id,
                    theme = theme,
                    type = o.optString("type", "open"),
                    text = o.getString("text"),
                    poles = poles,
                    temp = o.optInt("temp", 5),
                    kind = o.optString("kind", "position"),
                    risk = o.optString("risk", "safe"),
                    followups = fu
                )
            )
        }
        if (CUSTOM_THEME !in offThemes) {
            customCards(ctx).forEach { c ->
                if (c.id in offCards) return@forEach
                out.add(
                    CardData(
                        id = c.id,
                        theme = CUSTOM_THEME,
                        type = "open",
                        text = c.text,
                        poles = emptyList(),
                        temp = c.temp,
                        kind = "position",
                        risk = "safe",
                        followups = emptyList()
                    )
                )
            }
        }
        return out
    }
}
