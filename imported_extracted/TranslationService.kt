package com.tvtradutor.lite

import android.annotation.SuppressLint
import android.app.*
import android.content.Intent
import android.content.pm.ServiceInfo
import android.media.*
import android.media.projection.MediaProjection
import android.media.projection.MediaProjectionManager
import android.net.wifi.WifiManager
import android.os.Build
import android.os.PowerManager
import android.os.Environment
import android.os.IBinder
import android.os.StatFs
import android.speech.tts.TextToSpeech
import kotlinx.coroutines.*
import kotlinx.coroutines.channels.BufferOverflow
import kotlinx.coroutines.channels.Channel
import okhttp3.*
import okio.ByteString
import okio.ByteString.Companion.toByteString
import org.json.JSONObject
import java.util.Locale
import java.util.concurrent.TimeUnit
import kotlin.math.log10
import kotlin.math.max
import kotlin.math.sqrt

class TranslationService : Service() {

    private var cpuWakeLock: PowerManager.WakeLock? = null
    private var wifiHighPerfLock: WifiManager.WifiLock? = null

    private fun acquireBackgroundTvLocks(cfg: ConfigManager) {
        try {
            if (cfg.keepCpuWakeLock && cpuWakeLock == null) {
                val pm = getSystemService(Context.POWER_SERVICE) as PowerManager
                cpuWakeLock = pm.newWakeLock(PowerManager.PARTIAL_WAKE_LOCK, "TVTradutor::AtlasFlameCpuLock").apply {
                    setReferenceCounted(false)
                    acquire()
                }
            }
            if (cfg.wifiHighPerfLock && wifiHighPerfLock == null) {
                val wm = applicationContext.getSystemService(Context.WIFI_SERVICE) as WifiManager
                @Suppress("DEPRECATION")
                val mode = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) WifiManager.WIFI_MODE_FULL_LOW_LATENCY else WifiManager.WIFI_MODE_FULL_HIGH_PERF
                wifiHighPerfLock = wm.createWifiLock(mode, "TVTradutor::AtlasFlameWifiLock").apply {
                    setReferenceCounted(false)
                    acquire()
                }
            }
        } catch (_: Throwable) { }
    }

    private fun releaseBackgroundTvLocks() {
        try { if (cpuWakeLock?.isHeld == true) cpuWakeLock?.release() } catch (_: Throwable) { }
        try { if (wifiHighPerfLock?.isHeld == true) wifiHighPerfLock?.release() } catch (_: Throwable) { }
        cpuWakeLock = null
        wifiHighPerfLock = null
    }

    override fun onTaskRemoved(rootIntent: Intent?) {
        super.onTaskRemoved(rootIntent)
        try {
            val cfg = ConfigManager(this)
            if (cfg.backgroundGlobalTranslate || cfg.alwaysOnWifiAi) {
                val restart = Intent(applicationContext, TranslationService::class.java)
                if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
                    applicationContext.startForegroundService(restart)
                } else {
                    applicationContext.startService(restart)
                }
            }
        } catch (_: Throwable) { }
    }

    companion object {
        const val ACTION_STATUS = "com.tvtradutor.lite.STATUS"
        const val EXTRA_STATUS = "status"
        const val EXTRA_SUBTITLE = "subtitle"
        const val EXTRA_RAM_MB = "ram_mb"
        const val EXTRA_LATENCY_MS = "latency_ms"

        @Volatile
        var isRunning = false
    }

    private val scope = CoroutineScope(Dispatchers.IO + SupervisorJob())
    private lateinit var config: ConfigManager
    private lateinit var vault: SecurityVault
    private lateinit var overlay: SubtitleOverlay

    private var mediaProjection: MediaProjection? = null
    private var audioRecord: AudioRecord? = null
    private var webSocket: WebSocket? = null
    private var reconnectJob: Job? = null
    private var tts: TextToSpeech? = null
    private var ttsReady = false

    @Volatile
    private var isAuthenticated = false
    private var sessionAesKey: ByteArray = ByteArray(32)

    // Fila com backpressure: protege a RAM da TV Philco 4GB contra picos de rede
    private val audioSendChannel = Channel<ByteString>(capacity = 10, onBufferOverflow = BufferOverflow.DROP_OLDEST)

    private var isPaused = false
    private var lastRms = 0.0
    private var lastLatencyMs = 0L
    private var reconnectDelayMs = 1500L
    private var startedAtMs = 0L
    private var packetsSent = 0L
    private var packetsDroppedVad = 0L

    private var hpPrevIn = 0.0
    private var hpPrevOut = 0.0

    private val httpClient = OkHttpClient.Builder()
        .pingInterval(15, TimeUnit.SECONDS)
        .connectTimeout(6, TimeUnit.SECONDS)
        .readTimeout(0, TimeUnit.MILLISECONDS)
        .build()

    override fun onCreate() {
        super.onCreate()
        config = ConfigManager(this)
        vault = SecurityVault(this)
        overlay = SubtitleOverlay(this)
        tts = TextToSpeech(this) { st ->
            if (st == TextToSpeech.SUCCESS) {
                ttsReady = true
                applyTtsLocale()
            }
        }
    }

    private fun applyTtsLocale() {
        if (!ttsReady) return
        val locale = when (config.targetLang) {
            "en-US" -> Locale.US
            "es-ES" -> Locale("es", "ES")
            else -> Locale("pt", "BR")
        }
        tts?.language = locale
        tts?.setSpeechRate(config.ttsRate)
    }

    override fun onStartCommand(intent: Intent?, flags: Int, startId: Int): Int {
        when (intent?.action) {
            "STOP" -> {
                stopSelf()
                return START_NOT_STICKY
            }
            "REFRESH_STYLE" -> {
                overlay.applyStyle(config)
                applyTtsLocale()
                sessionAesKey = CryptoEngine.deriveAesKey(config.authToken)
                sendSecureJson(buildStateJson("tv_config_sync"))
                return START_STICKY
            }
        }

        // Trava de seguranca LAN-Only: impede envio de audio da sala para servidores desconhecidos fora da LAN
        if (config.lanOnlyEnforced && !TvSecurityGuard.isPrivateLanWebSocket(config.serverUrl)) {
            broadcastStatus("BLOQUEADO: URL fora da LAN", "")
            stopSelf()
            return START_NOT_STICKY
        }

        val useInternal = intent?.getBooleanExtra("USE_INTERNAL", config.useInternalAudio) ?: config.useInternalAudio
        val resultCode = intent?.getIntExtra("RESULT_CODE", Activity.RESULT_CANCELED) ?: Activity.RESULT_CANCELED
        val projectionData = intent?.getParcelableExtra<Intent>("DATA")

        sessionAesKey = CryptoEngine.deriveAesKey(config.authToken)
        startedAtMs = System.currentTimeMillis()
        startAsForeground(useInternal)
        overlay.show(config)
        isRunning = true

        if (useInternal && Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q && projectionData != null) {
            val mgr = getSystemService(MEDIA_PROJECTION_SERVICE) as MediaProjectionManager
            mediaProjection = mgr.getMediaProjection(resultCode, projectionData)
        }

        connectWebSocket()
        startAudioSenderWorker()
        startAudioCaptureLoop(useInternal)
        startTelemetryLoop()

        broadcastStatus("Autenticando HMAC-SHA256...", "")
        return START_STICKY
    }

    private fun startAsForeground(useInternal: Boolean) {
        val channelId = "tv_tradutor_v5_shield"
        val channel = NotificationChannel(channelId, "TV Tradutor IA v5 Shield", NotificationManager.IMPORTANCE_LOW)
        getSystemService(NotificationManager::class.java).createNotificationChannel(channel)

        val notification = Notification.Builder(this, channelId)
            .setContentTitle("TV Tradutor IA v5 Shield ativo")
            .setContentText("Criptografia AES-256-GCM + Legendas IA")
            .setSmallIcon(android.R.drawable.ic_lock_idle_lock)
            .build()

        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {
            val type = if (useInternal) ServiceInfo.FOREGROUND_SERVICE_TYPE_MEDIA_PROJECTION else ServiceInfo.FOREGROUND_SERVICE_TYPE_MICROPHONE
            startForeground(505, notification, type)
        } else {
            startForeground(505, notification)
        }
    }

    private fun connectWebSocket() {
        reconnectJob?.cancel()
        webSocket?.cancel()
        isAuthenticated = false

        val req = Request.Builder().url(config.serverUrl).build()
        webSocket = httpClient.newWebSocket(req, object : WebSocketListener() {
            override fun onOpen(ws: WebSocket, response: Response) {
                reconnectDelayMs = 1500L
                broadcastStatus("Aguardando desafio HMAC...", "")
            }

            override fun onMessage(ws: WebSocket, text: String) {
                handleIncomingMessage(ws, text)
            }

            override fun onFailure(ws: WebSocket, t: Throwable, response: Response?) {
                isAuthenticated = false
                broadcastStatus("Reconectando (${t.message ?: "rede"})...", "")
                scheduleReconnect()
            }

            override fun onClosed(ws: WebSocket, code: Int, reason: String) {
                isAuthenticated = false
                if (isRunning) scheduleReconnect()
            }
        })
    }

    private fun scheduleReconnect() {
        reconnectJob?.cancel()
        reconnectJob = scope.launch {
            delay(reconnectDelayMs)
            reconnectDelayMs = (reconnectDelayMs * 2).coerceAtMost(12000L)
            if (isRunning) connectWebSocket()
        }
    }

    private fun sendSecureJson(json: JSONObject) {
        val ws = webSocket ?: return
        if (isAuthenticated && config.e2eeEnabled) {
            val (nonceB64, cipherB64) = CryptoEngine.encryptText(json.toString(), sessionAesKey)
            val env = JSONObject().apply {
                put("type", "enc")
                put("nonce", nonceB64)
                put("payload", cipherB64)
            }
            ws.send(env.toString())
        } else {
            ws.send(json.toString())
        }
    }

    private fun handleIncomingMessage(ws: WebSocket, raw: String) {
        try {
            var json = JSONObject(raw)
            // 1. Handshake Challenge-Response Anti-Replay (HMAC-SHA256)
            when (json.optString("type")) {
                "auth_challenge" -> {
                    val nonce = json.getString("nonce")
                    val ts = System.currentTimeMillis() / 1000L
                    val sig = CryptoEngine.hmacSha256Hex(config.authToken, "$nonce:$ts:tv")
                    val reply = JSONObject().apply {
                        put("type", "auth_response")
                        put("role", "tv")
                        put("nonce", nonce)
                        put("ts", ts)
                        put("sig", sig)
                        put("e2ee", config.e2eeEnabled)
                    }
                    ws.send(reply.toString())
                    return
                }
                "auth_ok" -> {
                    isAuthenticated = true
                    sendSecureJson(buildStateJson("hello"))
                    broadcastStatus("Blindado AES-256-GCM", "")
                    overlay.updateSubtitle("TV Tradutor v5 conectado (AES-256)", ttlMs = 3000L)
                    return
                }
                "auth_error" -> {
                    isAuthenticated = false
                    val reason = json.optString("reason", "Token invalido")
                    broadcastStatus("AUTH NEGADA: $reason", "")
                    overlay.updateSubtitle("Erro de seguranca: $reason", ttlMs = 5000L)
                    return
                }
                "enc" -> {
                    val plain = CryptoEngine.decryptText(
                        json.getString("nonce"),
                        json.getString("payload"),
                        sessionAesKey
                    ) ?: return
                    json = JSONObject(plain)
                }
            }

            // 2. Mensagens autenticadas (ja decifradas)
            when (json.optString("type")) {
                "subtitle" -> {
                    val text = json.optString("text", "").trim()
                    val original = json.optString("original", "").trim()
                    lastLatencyMs = json.optLong("latency_ms", 0L)
                    if (text.isNotEmpty()) {
                        overlay.updateSubtitle(text, original, config.bilingualMode)
                        if (config.ttsEnabled && ttsReady && !isPaused) {
                            tts?.speak(text, TextToSpeech.QUEUE_FLUSH, null, "tv_sub_${System.currentTimeMillis()}")
                        }
                        broadcastStatus("AES-256 (${lastLatencyMs} ms)", text)
                    }
                }
                "config" -> {
                    if (json.has("preset")) config.applyPreset(json.getString("preset"))
                    if (json.has("source_lang")) config.sourceLang = json.getString("source_lang")
                    if (json.has("target_lang")) config.targetLang = json.getString("target_lang")
                    if (json.has("bilingual")) config.bilingualMode = json.getBoolean("bilingual")
                    if (json.has("position")) config.position = json.getString("position")
                    if (json.has("font_size")) config.fontSizeSp = json.getDouble("font_size").toFloat()
                    if (json.has("font_family")) config.fontFamily = json.getString("font_family")
                    if (json.has("y_offset")) config.yOffsetPx = json.getInt("y_offset")
                    if (json.has("bg_opacity")) config.bgOpacityPct = json.getInt("bg_opacity")
                    if (json.has("text_color")) config.textColorHex = json.getString("text_color")
                    if (json.has("max_lines")) config.maxLines = json.getInt("max_lines")
                    if (json.has("auto_hide_sec")) config.autoHideSec = json.getInt("auto_hide_sec")
                    if (json.has("vad_threshold")) config.vadThreshold = json.getDouble("vad_threshold")
                    if (json.has("audio_gain")) config.audioGain = json.getDouble("audio_gain").toFloat()
                    if (json.has("high_pass")) config.highPassFilter = json.getBoolean("high_pass")
                    if (json.has("tts_enabled")) config.ttsEnabled = json.getBoolean("tts_enabled")
                    if (json.has("tts_rate")) config.ttsRate = json.getDouble("tts_rate").toFloat()
                    if (json.has("eco_ram_mode")) config.ecoRamMode = json.getBoolean("eco_ram_mode")
                    if (json.has("e2ee")) config.e2eeEnabled = json.getBoolean("e2ee")
                    if (json.has("zero_log")) config.zeroLogPrivacy = json.getBoolean("zero_log")
                    if (json.has("glossary")) config.glossary = json.getString("glossary")
                    if (json.has("paused")) {
                        isPaused = json.getBoolean("paused")
                        overlay.setPaused(isPaused)
                        if (isPaused) tts?.stop()
                    }
                    overlay.applyStyle(config)
                    applyTtsLocale()
                }
            }
        } catch (_: Exception) {
        }
    }

    private fun buildStateJson(type: String): JSONObject {
        val audit = TvSecurityGuard.runAudit(this, config, vault)
        return JSONObject().apply {
            put("type", type)
            put("device", "Philco 40 Android TV (${Build.MODEL})")
            put("android_sdk", Build.VERSION.SDK_INT)
            put("source_lang", config.sourceLang)
            put("target_lang", config.targetLang)
            put("bilingual", config.bilingualMode)
            put("position", config.position)
            put("font_size", config.fontSizeSp)
            put("font_family", config.fontFamily)
            put("y_offset", config.yOffsetPx)
            put("bg_opacity", config.bgOpacityPct)
            put("text_color", config.textColorHex)
            put("max_lines", config.maxLines)
            put("auto_hide_sec", config.autoHideSec)
            put("vad_threshold", config.vadThreshold)
            put("audio_gain", config.audioGain)
            put("high_pass", config.highPassFilter)
            put("tts_enabled", config.ttsEnabled)
            put("tts_rate", config.ttsRate)
            put("eco_ram_mode", config.ecoRamMode)
            put("e2ee", config.e2eeEnabled)
            put("zero_log", config.zeroLogPrivacy)
            put("security_score", audit.score)
            put("adb_warning", audit.adbEnabled)
            put("audio_mode", if (config.useInternalAudio) "interno" else "microfone")
            put("glossary", config.glossary)
        }
    }

    private fun startAudioSenderWorker() {
        scope.launch {
            for (chunk in audioSendChannel) {
                if (!isRunning) break
                if (isAuthenticated) {
                    webSocket?.send(chunk)
                }
            }
        }
    }

    @SuppressLint("MissingPermission")
    private fun startAudioCaptureLoop(useInternal: Boolean) {
        val sampleRate = 16000
        val minBuf = AudioRecord.getMinBufferSize(sampleRate, AudioFormat.CHANNEL_IN_MONO, AudioFormat.ENCODING_PCM_16BIT)
        val frameBytes = (sampleRate * 2) / 4 // 250ms = 8 KB

        audioRecord = if (useInternal && Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q && mediaProjection != null) {
            val captureCfg = AudioPlaybackCaptureConfiguration.Builder(mediaProjection!!)
                .addMatchingUsage(AudioAttributes.USAGE_MEDIA)
                .addMatchingUsage(AudioAttributes.USAGE_GAME)
                .addMatchingUsage(AudioAttributes.USAGE_UNKNOWN)
                .build()

            val fmt = AudioFormat.Builder()
                .setEncoding(AudioFormat.ENCODING_PCM_16BIT)
                .setSampleRate(sampleRate)
                .setChannelMask(AudioFormat.CHANNEL_IN_MONO)
                .build()

            AudioRecord.Builder()
                .setAudioFormat(fmt)
                .setBufferSizeInBytes(maxOf(minBuf * 2, frameBytes * 4))
                .setAudioPlaybackCaptureConfig(captureCfg)
                .build()
        } else {
            AudioRecord(
                MediaRecorder.AudioSource.MIC,
                sampleRate,
                AudioFormat.CHANNEL_IN_MONO,
                AudioFormat.ENCODING_PCM_16BIT,
                maxOf(minBuf * 2, frameBytes * 4)
            )
        }

        audioRecord?.startRecording()

        scope.launch {
            val buffer = ByteArray(frameBytes)
            var hangoverFrames = 0

            while (isActive && isRunning) {
                val read = audioRecord?.read(buffer, 0, buffer.size) ?: 0
                if (read <= 0 || isPaused || !isAuthenticated) continue

                val rms = processAudioAndMeasureRms(buffer, read, config.audioGain, config.highPassFilter)
                lastRms = rms

                val isSpeech = rms >= config.vadThreshold
                if (isSpeech) hangoverFrames = 4

                if (isSpeech || hangoverFrames > 0) {
                    if (!isSpeech) hangoverFrames--
                    packetsSent++
                    val payload = if (config.e2eeEnabled) {
                        CryptoEngine.encryptBinaryFrame(buffer, read, sessionAesKey).toByteString()
                    } else {
                        buffer.toByteString(0, read)
                    }
                    audioSendChannel.trySend(payload)
                } else {
                    packetsDroppedVad++
                }
            }
        }
    }

    private fun processAudioAndMeasureRms(pcm: ByteArray, length: Int, gain: Float, useHp: Boolean): Double {
        var sumSq = 0.0
        var samples = 0
        var i = 0
        val alpha = 0.955
        val modify = useHp || gain != 1.0f

        while (i + 1 < length) {
            val raw = ((pcm[i + 1].toInt() shl 8) or (pcm[i].toInt() and 0xFF)).toShort().toDouble()
            var v = raw
            if (useHp) {
                val hp = alpha * (hpPrevOut + v - hpPrevIn)
                hpPrevIn = v
                hpPrevOut = hp
                v = hp
            }
            if (gain != 1.0f) v *= gain
            val clamped = v.toInt().coerceIn(-32768, 32767)
            if (modify) {
                pcm[i] = (clamped and 0xFF).toByte()
                pcm[i + 1] = ((clamped ushr 8) and 0xFF).toByte()
            }
            val d = clamped.toDouble()
            sumSq += d * d
            samples++
            i += 2
        }
        return if (samples > 0) sqrt(sumSq / samples) else 0.0
    }

    private fun getFreeStorageMb(): Long {
        return try {
            val stat = StatFs(Environment.getDataDirectory().path)
            (stat.availableBlocksLong * stat.blockSizeLong) / (1024 * 1024)
        } catch (_: Exception) { 0L }
    }

    private fun startTelemetryLoop() {
        scope.launch {
            val rt = Runtime.getRuntime()
            while (isActive && isRunning) {
                delay(if (config.ecoRamMode) 1500L else 1000L)
                if (!isAuthenticated) continue
                val usedRamMb = (rt.totalMemory() - rt.freeMemory()) / (1024 * 1024)
                val db = if (lastRms > 1.0) (20.0 * log10(lastRms / 32768.0)).toInt() else -90
                val totalPkts = max(1L, packetsSent + packetsDroppedVad)
                val vadSavedPct = ((packetsDroppedVad * 100) / totalPkts).toInt()
                val telemetry = JSONObject().apply {
                    put("type", "telemetry")
                    put("app_ram_mb", usedRamMb)
                    put("free_storage_mb", getFreeStorageMb())
                    put("rms", lastRms.toInt())
                    put("db", db)
                    put("vad_active", lastRms >= config.vadThreshold)
                    put("vad_saved_pct", vadSavedPct)
                    put("latency_ms", lastLatencyMs)
                    put("e2ee_active", config.e2eeEnabled)
                    put("uptime_sec", (System.currentTimeMillis() - startedAtMs) / 1000)
                    put("paused", isPaused)
                }
                sendSecureJson(telemetry)
            }
        }
    }

    private fun broadcastStatus(status: String, subtitle: String) {
        val rt = Runtime.getRuntime()
        val ramMb = (rt.totalMemory() - rt.freeMemory()) / (1024 * 1024)
        sendBroadcast(Intent(ACTION_STATUS).apply {
            setPackage(packageName)
            putExtra(EXTRA_STATUS, status)
            putExtra(EXTRA_SUBTITLE, subtitle)
            putExtra(EXTRA_RAM_MB, ramMb)
            putExtra(EXTRA_LATENCY_MS, lastLatencyMs)
        })
    }

    override fun onDestroy() {
        isRunning = false
        isAuthenticated = false
        reconnectJob?.cancel()
        audioSendChannel.close()
        scope.cancel()
        try { audioRecord?.stop() } catch (_: Exception) {}
        audioRecord?.release()
        mediaProjection?.stop()
        webSocket?.close(1000, "Encerrado pelo usuario")
        tts?.stop()
        tts?.shutdown()
        overlay.hide()
        broadcastStatus("Parado", "")
        super.onDestroy()
    }

    override fun onBind(intent: Intent?): IBinder? = null
}
