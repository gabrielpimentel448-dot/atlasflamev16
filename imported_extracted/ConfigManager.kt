package com.tvtradutor.lite

import android.content.Context
import android.os.Build

class ConfigManager(context: Context) {
    private val prefs = context.getSharedPreferences("tv_tradutor_v5_prefs", Context.MODE_PRIVATE)
    private val vault = SecurityVault(context)

    var serverUrl: String
        get() = prefs.getString("server_url", "ws://192.168.1.100:8765/tv") ?: "ws://192.168.1.100:8765/tv"
        set(value) = prefs.edit().putString("server_url", value.trim()).apply()

    // Token secreto guardado cifrado no Android Keystore
    var authToken: String
        get() = vault.getSecret("pairing_token", "PHILCO-SHIELD-2026")
        set(value) = vault.putSecret("pairing_token", value.trim())

    var e2eeEnabled: Boolean
        get() = prefs.getBoolean("e2ee_enabled", true)
        set(value) = prefs.edit().putBoolean("e2ee_enabled", value).apply()

    var lanOnlyEnforced: Boolean
        get() = prefs.getBoolean("lan_only_enforced", true)
        set(value) = prefs.edit().putBoolean("lan_only_enforced", value).apply()

    var screenProtectFlagSecure: Boolean
        get() = prefs.getBoolean("screen_protect", true)
        set(value) = prefs.edit().putBoolean("screen_protect", value).apply()

    var zeroLogPrivacy: Boolean
        get() = prefs.getBoolean("zero_log", true)
        set(value) = prefs.edit().putBoolean("zero_log", value).apply()

    var sourceLang: String
        get() = prefs.getString("source_lang", "auto") ?: "auto"
        set(value) = prefs.edit().putString("source_lang", value).apply()

    var targetLang: String
        get() = prefs.getString("target_lang", "pt-BR") ?: "pt-BR"
        set(value) = prefs.edit().putString("target_lang", value).apply()

    var bilingualMode: Boolean
        get() = prefs.getBoolean("bilingual_mode", false)
        set(value) = prefs.edit().putBoolean("bilingual_mode", value).apply()

    var position: String
        get() = prefs.getString("position", "bottom") ?: "bottom"
        set(value) = prefs.edit().putString("position", if (value == "top") "top" else "bottom").apply()

    var fontSizeSp: Float
        get() = prefs.getFloat("font_size", 24f)
        set(value) = prefs.edit().putFloat("font_size", value.coerceIn(14f, 44f)).apply()

    var fontFamily: String
        get() = prefs.getString("font_family", "sans") ?: "sans"
        set(value) = prefs.edit().putString("font_family", value).apply()

    var yOffsetPx: Int
        get() = prefs.getInt("y_offset", 56)
        set(value) = prefs.edit().putInt("y_offset", value.coerceIn(12, 320)).apply()

    var bgOpacityPct: Int
        get() = prefs.getInt("bg_opacity", 78)
        set(value) = prefs.edit().putInt("bg_opacity", value.coerceIn(0, 95)).apply()

    var textColorHex: String
        get() = prefs.getString("text_color", "#FFFFFF") ?: "#FFFFFF"
        set(value) = prefs.edit().putString("text_color", value).apply()

    var maxLines: Int
        get() = prefs.getInt("max_lines", 2)
        set(value) = prefs.edit().putInt("max_lines", value.coerceIn(1, 3)).apply()

    var autoHideSec: Int
        get() = prefs.getInt("auto_hide_sec", 6)
        set(value) = prefs.edit().putInt("auto_hide_sec", value.coerceIn(2, 15)).apply()

    var vadThreshold: Double
        get() = prefs.getFloat("vad_threshold", 320f).toDouble()
        set(value) = prefs.edit().putFloat("vad_threshold", value.toFloat().coerceIn(80f, 2000f)).apply()

    var audioGain: Float
        get() = prefs.getFloat("audio_gain", 1.0f)
        set(value) = prefs.edit().putFloat("audio_gain", value.coerceIn(0.5f, 3.0f)).apply()

    var highPassFilter: Boolean
        get() = prefs.getBoolean("high_pass_filter", true)
        set(value) = prefs.edit().putBoolean("high_pass_filter", value).apply()

    var useInternalAudio: Boolean
        get() = prefs.getBoolean("use_internal_audio", Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q)
        set(value) = prefs.edit().putBoolean("use_internal_audio", value).apply()

    var ttsEnabled: Boolean
        get() = prefs.getBoolean("tts_enabled", false)
        set(value) = prefs.edit().putBoolean("tts_enabled", value).apply()

    var ttsRate: Float
        get() = prefs.getFloat("tts_rate", 1.15f)
        set(value) = prefs.edit().putFloat("tts_rate", value.coerceIn(0.75f, 1.8f)).apply()

    var ecoRamMode: Boolean
        get() = prefs.getBoolean("eco_ram_mode", false)
        set(value) = prefs.edit().putBoolean("eco_ram_mode", value).apply()

    var autoStartBoot: Boolean
        get() = prefs.getBoolean("auto_start_boot", true)
        set(value) = prefs.edit().putBoolean("auto_start_boot", value).apply()

    var glossary: String
        get() = prefs.getString("glossary", "") ?: ""
        set(value) = prefs.edit().putString("glossary", value.trim()).apply()

    fun applyPreset(preset: String) {
        when (preset) {
            "anime" -> {
                sourceLang = "auto"; targetLang = "pt-BR"; bilingualMode = true
                textColorHex = "#FACC15"; bgOpacityPct = 75; fontSizeSp = 24f
                position = "bottom"; yOffsetPx = 56; highPassFilter = true
            }
            "youtube" -> {
                sourceLang = "en"; targetLang = "pt-BR"; bilingualMode = false
                textColorHex = "#FFFFFF"; bgOpacityPct = 82; fontSizeSp = 22f
                position = "bottom"; yOffsetPx = 48; highPassFilter = true
            }
            "cinema" -> {
                sourceLang = "auto"; targetLang = "pt-BR"; bilingualMode = false
                textColorHex = "#FFFFFF"; bgOpacityPct = 65; fontSizeSp = 26f
                fontFamily = "serif"; position = "bottom"; yOffsetPx = 36
            }
            "shield_max" -> {
                e2eeEnabled = true; lanOnlyEnforced = true
                screenProtectFlagSecure = true; zeroLogPrivacy = true; ecoRamMode = true
            }
        }
    }

    fun resetDefaults() {
        val keepUrl = serverUrl
        val keepToken = authToken
        prefs.edit().clear().apply()
        serverUrl = keepUrl
        authToken = keepToken
    }

    var atlasFlameV10Enabled: Boolean
        get() = prefs.getBoolean("atlasflame_v10_enabled", true)
        set(value) = prefs.edit().putBoolean("atlasflame_v10_enabled", value).apply()

    var alwaysOnWifiAi: Boolean
        get() = prefs.getBoolean("always_on_wifi_ai", true)
        set(value) = prefs.edit().putBoolean("always_on_wifi_ai", value).apply()

    var forcePtBrAllSubtitles: Boolean
        get() = prefs.getBoolean("force_ptbr_all_subtitles", true)
        set(value) = prefs.edit().putBoolean("force_ptbr_all_subtitles", value).apply()

    var atlasFlameV11Enabled: Boolean
        get() = prefs.getBoolean("atlasflame_v11_enabled", true)
        set(value) = prefs.edit().putBoolean("atlasflame_v11_enabled", value).apply()

    var backgroundGlobalTranslate: Boolean
        get() = prefs.getBoolean("bg_global_translate", true)
        set(value) = prefs.edit().putBoolean("bg_global_translate", value).apply()

    var translateAllApps: Boolean
        get() = prefs.getBoolean("translate_all_apps", true)
        set(value) = prefs.edit().putBoolean("translate_all_apps", value).apply()

    var wifiHighPerfLock: Boolean
        get() = prefs.getBoolean("wifi_high_perf_lock", true)
        set(value) = prefs.edit().putBoolean("wifi_high_perf_lock", value).apply()

    var keepCpuWakeLock: Boolean
        get() = prefs.getBoolean("keep_cpu_wake_lock", true)
        set(value) = prefs.edit().putBoolean("keep_cpu_wake_lock", value).apply()

    var autoDiscoverOnDisconnect: Boolean
        get() = prefs.getBoolean("auto_discover_on_disconnect", true)
        set(value) = prefs.edit().putBoolean("auto_discover_on_disconnect", value).apply()

    var tvOverscanSafeMarginDp: Int
        get() = prefs.getInt("tv_overscan_safe_margin_dp", 24)
        set(value) = prefs.edit().putInt("tv_overscan_safe_margin_dp", value.coerceIn(0, 96)).apply()

    var mobileMotoG60Mode: Boolean
        get() = prefs.getBoolean("mobile_motog60_mode", true)
        set(value) = prefs.edit().putBoolean("mobile_motog60_mode", value).apply()

    var draggableTouchOverlay: Boolean
        get() = prefs.getBoolean("draggable_touch_overlay", true)
        set(value) = prefs.edit().putBoolean("draggable_touch_overlay", value).apply()

    var internalAudioCaptureAndroid11: Boolean
        get() = prefs.getBoolean("internal_audio_android11", true)
        set(value) = prefs.edit().putBoolean("internal_audio_android11", value).apply()

    var allowMobileDataAndWifi: Boolean
        get() = prefs.getBoolean("allow_mobile_data_wifi", true)
        set(value) = prefs.edit().putBoolean("allow_mobile_data_wifi", value).apply()
}
