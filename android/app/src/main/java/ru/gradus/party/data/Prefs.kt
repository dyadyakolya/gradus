package ru.gradus.party.data

import android.content.Context

object Prefs {
    private const val FILE = "gradus"
    private fun sp(c: Context) = c.getSharedPreferences(FILE, Context.MODE_PRIVATE)

    fun ageConfirmed(c: Context): Boolean = sp(c).getBoolean("age", false)
    fun setAgeConfirmed(c: Context, v: Boolean) = sp(c).edit().putBoolean("age", v).apply()

    fun introSeen(c: Context): Boolean = sp(c).getBoolean("intro", false)
    fun setIntroSeen(c: Context) = sp(c).edit().putBoolean("intro", true).apply()

    fun darkRoom(c: Context): Boolean = sp(c).getBoolean("dark", false)
    fun setDarkRoom(c: Context, v: Boolean) = sp(c).edit().putBoolean("dark", v).apply()

    fun blocked(c: Context): Set<String> =
        sp(c).getStringSet("blocked", emptySet()) ?: emptySet()

    fun block(c: Context, id: String) {
        sp(c).edit().putStringSet("blocked", blocked(c) + id).apply()
    }

    fun customThemes(c: Context): String =
        sp(c).getString("custom_themes", "[]") ?: "[]"

    fun setCustomThemes(c: Context, json: String) =
        sp(c).edit().putString("custom_themes", json).apply()

    fun customCards(c: Context): String =
        sp(c).getString("custom_cards", "[]") ?: "[]"

    fun setCustomCards(c: Context, json: String) =
        sp(c).edit().putString("custom_cards", json).apply()

    fun timerMinutes(c: Context): Int = sp(c).getInt("timer_minutes", 2)

    fun setTimerMinutes(c: Context, v: Int) =
        sp(c).edit().putInt("timer_minutes", v).apply()

    fun offThemes(c: Context): Set<String> =
        sp(c).getStringSet("off_themes", emptySet()) ?: emptySet()

    fun setOffThemes(c: Context, v: Set<String>) =
        sp(c).edit().putStringSet("off_themes", v).apply()

    fun offCards(c: Context): Set<String> =
        sp(c).getStringSet("off_cards", emptySet()) ?: emptySet()

    fun setOffCards(c: Context, v: Set<String>) =
        sp(c).edit().putStringSet("off_cards", v).apply()
}
