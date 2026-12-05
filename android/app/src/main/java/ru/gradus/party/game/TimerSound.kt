package ru.gradus.party.game

import android.content.Context
import android.media.AudioAttributes
import android.media.SoundPool
import android.util.Log
import ru.gradus.party.R

/**
 * Короткий сигнал, когда таймер дошёл до нуля.
 * SoundPool, потому что звук короткий и должен звучать без задержки.
 */
object TimerSound {

    private var pool: SoundPool? = null
    private var soundId = 0
    private var ready = false

    fun init(c: Context) {
        if (pool != null) return
        val attrs = AudioAttributes.Builder()
            .setUsage(AudioAttributes.USAGE_ASSISTANCE_SONIFICATION)
            .setContentType(AudioAttributes.CONTENT_TYPE_SONIFICATION)
            .build()
        val p = SoundPool.Builder()
            .setMaxStreams(2)
            .setAudioAttributes(attrs)
            .build()
        p.setOnLoadCompleteListener { _, _, status ->
            ready = status == 0
            Log.d("Gradus", "timer sound loaded, status=$status")
        }
        soundId = p.load(c, R.raw.timer_end, 1)
        pool = p
    }

    fun play() {
        val p = pool ?: return
        if (!ready) {
            Log.d("Gradus", "timer sound skipped: not loaded yet")
            return
        }
        p.play(soundId, 1f, 1f, 1, 0, 1f)
        Log.d("Gradus", "timer sound played")
    }
}
