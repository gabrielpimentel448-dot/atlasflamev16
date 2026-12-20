package com.atlasflame.tv

import android.content.Context
import android.graphics.Color
import android.graphics.Typeface
import android.view.Gravity
import android.widget.TextView

class SubtitleOverlayView(context: Context) : TextView(context) {
    init {
        gravity = Gravity.CENTER
        setPadding(28, 14, 28, 14)
        applyStyle("sans-serif", 28f, "#FFFFFF", 0.78f)
    }

    fun applyStyle(fontFamily: String, sizeSp: Float, colorHex: String, bgOpacity: Float) {
        typeface = Typeface.create(fontFamily, Typeface.BOLD)
        textSize = sizeSp
        setTextColor(Color.parseColor(colorHex))
        val alpha = (bgOpacity.coerceIn(0f, 1f) * 255).toInt()
        setBackgroundColor(Color.argb(alpha, 0, 0, 0))
    }
}
