package com.tvtradutor.lite

import android.content.Context
import android.graphics.Color
import android.graphics.PixelFormat
import android.graphics.Typeface
import android.graphics.drawable.GradientDrawable
import android.os.Handler
import android.os.Looper
import android.view.Gravity
import android.view.MotionEvent
import android.view.View
import android.view.WindowManager
import android.widget.LinearLayout
import android.widget.TextView

class SubtitleOverlay(private val context: Context) {

    private val windowManager = context.getSystemService(Context.WINDOW_SERVICE) as WindowManager
    private val mainHandler = Handler(Looper.getMainLooper())

    private var container: LinearLayout? = null
    private var originalView: TextView? = null
    private var translatedView: TextView? = null
    private var layoutParams: WindowManager.LayoutParams? = null

    private var isPaused = false
    private var autoHideMs = 6000L
    private var ecoMode = true

    private val hideRunnable = Runnable {
        if (ecoMode) {
            container?.visibility = View.GONE
        } else {
            container?.animate()?.alpha(0f)?.setDuration(180)?.withEndAction {
                container?.visibility = View.GONE
            }?.start()
        }
    }

    fun show(config: ConfigManager) {
        mainHandler.post {
            ecoMode = config.ecoRamMode
            autoHideMs = config.autoHideSec * 1000L
            val overscanPx = (config.tvOverscanSafeMarginDp * context.resources.displayMetrics.density).toInt()
            layoutParams?.y = overscanPx
            if (container != null) {
                applyStyle(config)
                return@post
            }

            val box = LinearLayout(context).apply {
                orientation = LinearLayout.VERTICAL
                gravity = Gravity.CENTER_HORIZONTAL
                setPadding(28, 12, 28, 12)
            }

                        var startRawX = 0f
            var startRawY = 0f
            var startParamX = 0
            var startParamY = 0
            box.setOnTouchListener { _, event ->
                val lp = layoutParams ?: return@setOnTouchListener false
                when (event.action) {
                    MotionEvent.ACTION_DOWN -> {
                        startRawX = event.rawX
                        startRawY = event.rawY
                        startParamX = lp.x
                        startParamY = lp.y
                        true
                    }
                    MotionEvent.ACTION_MOVE -> {
                        lp.x = startParamX + (event.rawX - startRawX).toInt()
                        lp.y = startParamY - (event.rawY - startRawY).toInt()
                        try { windowManager.updateViewLayout(box, lp) } catch (_: Throwable) { }
                        true
                    }
                    else -> false
                }
            }

            val tvOrig = TextView(context).apply {
                textSize = (config.fontSizeSp * 0.66f).coerceAtLeast(12f)
                setTextColor(Color.parseColor("#CBD5E1"))
                gravity = Gravity.CENTER
                maxLines = 1
                visibility = View.GONE
                setShadowLayer(4f, 1.5f, 1.5f, Color.BLACK)
            }

            val tvMain = TextView(context).apply {
                text = "AtlasFlame IA • Moto G60 (PT-BR)"
                textSize = config.fontSizeSp
                gravity = Gravity.CENTER
                maxLines = config.maxLines
                maxWidth = (context.resources.displayMetrics.widthPixels * 0.88f).toInt()
                setShadowLayer(6f, 2f, 2f, Color.BLACK)
            }

            box.addView(tvOrig)
            box.addView(tvMain)

            val vertGravity = if (config.position == "top") Gravity.TOP else Gravity.BOTTOM
            val params = WindowManager.LayoutParams(
                WindowManager.LayoutParams.WRAP_CONTENT,
                WindowManager.LayoutParams.WRAP_CONTENT,
                WindowManager.LayoutParams.TYPE_APPLICATION_OVERLAY,
                WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE or
                    WindowManager.LayoutParams.FLAG_NOT_TOUCHABLE or
                    WindowManager.LayoutParams.FLAG_LAYOUT_IN_SCREEN,
                PixelFormat.TRANSLUCENT
            ).apply {
                gravity = vertGravity or Gravity.CENTER_HORIZONTAL
                y = config.yOffsetPx
            }

            try {
                windowManager.addView(box, params)
                container = box
                originalView = tvOrig
                translatedView = tvMain
                layoutParams = params
                applyStyle(config)
                box.visibility = View.VISIBLE
                scheduleAutoHide(3200L)
            } catch (_: Exception) {
                // SYSTEM_ALERT_WINDOW precisa estar liberado via ADB
            }
        }
    }

    fun applyStyle(config: ConfigManager) {
        mainHandler.post {
            ecoMode = config.ecoRamMode
            autoHideMs = config.autoHideSec * 1000L
            val box = container ?: return@post
            val tvMain = translatedView ?: return@post
            val tvOrig = originalView ?: return@post
            val lp = layoutParams ?: return@post

            val alphaInt = ((config.bgOpacityPct / 100f) * 255).toInt().coerceIn(0, 245)
            val bg = GradientDrawable().apply {
                setColor(Color.argb(alphaInt, 5, 9, 18))
                cornerRadius = 14f
                if (alphaInt > 25) {
                    val strokeColor = if (config.e2eeEnabled) Color.argb(110, 16, 185, 129) else Color.argb(95, 56, 189, 248)
                    setStroke(2, strokeColor)
                }
            }
            box.background = bg

            val tf = when (config.fontFamily) {
                "serif" -> Typeface.create(Typeface.SERIF, Typeface.BOLD)
                "mono" -> Typeface.create(Typeface.MONOSPACE, Typeface.BOLD)
                else -> Typeface.create(Typeface.SANS_SERIF, Typeface.BOLD)
            }
            tvMain.typeface = tf
            tvMain.textSize = config.fontSizeSp.coerceIn(14f, 44f)
            tvMain.maxLines = config.maxLines.coerceIn(1, 3)
            tvOrig.textSize = (config.fontSizeSp * 0.66f).coerceAtLeast(12f)

            try { tvMain.setTextColor(Color.parseColor(config.textColorHex)) } catch (_: Exception) { tvMain.setTextColor(Color.WHITE) }

            val vertGravity = if (config.position == "top") Gravity.TOP else Gravity.BOTTOM
            lp.gravity = vertGravity or Gravity.CENTER_HORIZONTAL
            lp.y = config.yOffsetPx.coerceIn(12, 320)
            try { windowManager.updateViewLayout(box, lp) } catch (_: Exception) {}
        }
    }

    fun updateSubtitle(translated: String, original: String = "", bilingual: Boolean = false, ttlMs: Long? = null) {
        if (isPaused) return
        mainHandler.post {
            val box = container ?: return@post
            val tvMain = translatedView ?: return@post
            val tvOrig = originalView ?: return@post

            if (bilingual && original.isNotBlank()) {
                tvOrig.text = original
                tvOrig.visibility = View.VISIBLE
            } else {
                tvOrig.visibility = View.GONE
            }

            tvMain.text = translated
            box.alpha = 1f
            box.visibility = View.VISIBLE
            scheduleAutoHide(ttlMs ?: autoHideMs)
        }
    }

    fun setPaused(paused: Boolean) {
        isPaused = paused
        if (paused) mainHandler.post { container?.visibility = View.GONE }
    }

    private fun scheduleAutoHide(delayMs: Long) {
        mainHandler.removeCallbacks(hideRunnable)
        mainHandler.postDelayed(hideRunnable, delayMs)
    }

    fun hide() {
        mainHandler.removeCallbacks(hideRunnable)
        mainHandler.post {
            container?.let {
                try { windowManager.removeView(it) } catch (_: Exception) {}
                container = null; originalView = null; translatedView = null; layoutParams = null
            }
        }
    }
}
