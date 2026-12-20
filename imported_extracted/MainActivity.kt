package com.tvtradutor.lite

import android.Manifest
import android.app.Activity
import android.content.*
import android.content.pm.PackageManager
import android.graphics.Color
import android.graphics.Typeface
import android.media.projection.MediaProjectionManager
import android.os.Build
import android.os.Bundle
import android.os.Environment
import android.os.StatFs
import android.provider.Settings
import android.view.View
import android.view.WindowManager
import android.widget.*
import androidx.activity.result.contract.ActivityResultContracts
import androidx.appcompat.app.AppCompatActivity
import androidx.core.app.ActivityCompat
import androidx.core.content.ContextCompat
import kotlinx.coroutines.*

class MainActivity : AppCompatActivity() {

    private val uiScope = CoroutineScope(Dispatchers.Main + SupervisorJob())
    private lateinit var config: ConfigManager
    private lateinit var vault: SecurityVault

    private lateinit var txtHealthBar: TextView
    private lateinit var txtShieldBadge: TextView
    private lateinit var txtLiveBadge: TextView
    private lateinit var txtPermChecklist: TextView
    private lateinit var txtSecurityReport: TextView
    private lateinit var txtPreviewOrig: TextView
    private lateinit var txtPreviewBox: TextView
    private lateinit var txtLastSubtitle: TextView
    private lateinit var edtServerUrl: EditText
    private lateinit var edtAuthToken: EditText

    private lateinit var tabHome: Button
    private lateinit var tabAudio: Button
    private lateinit var tabStyle: Button
    private lateinit var tabSecurity: Button
    private lateinit var tabSystem: Button
    private lateinit var panelHome: View
    private lateinit var panelAudio: View
    private lateinit var panelStyle: View
    private lateinit var panelSecurity: View
    private lateinit var panelSystem: View

    private lateinit var btnToggleSourceLang: Button
    private lateinit var btnToggleTargetLang: Button
    private lateinit var btnToggleAudioSource: Button
    private lateinit var btnToggleHighPass: Button
    private lateinit var btnToggleVad: Button
    private lateinit var btnToggleGain: Button
    private lateinit var btnToggleTts: Button
    private lateinit var btnToggleTtsRate: Button

    private lateinit var btnToggleBilingual: Button
    private lateinit var btnTogglePosition: Button
    private lateinit var btnToggleColor: Button
    private lateinit var btnToggleOpacity: Button
    private lateinit var btnToggleFontFamily: Button
    private lateinit var btnToggleAutoHide: Button

    private lateinit var btnToggleE2ee: Button
    private lateinit var btnToggleLanOnly: Button
    private lateinit var btnToggleScreenProtect: Button
    private lateinit var btnToggleZeroLog: Button

    private lateinit var btnToggleEcoMode: Button
    private lateinit var btnToggleBoot: Button

    private val sourceLangs = listOf("auto" to "Auto", "zh" to "Chines", "ja" to "Japones", "en" to "Ingles", "ko" to "Coreano", "es" to "Espanhol")
    private val targetLangs = listOf("pt-BR" to "Portugues (BR)", "en" to "Ingles", "zh" to "Chines (ZH)", "ja" to "Japones (JA)", "ko" to "Coreano (KO)")
    private val colorChoices = listOf("#FFFFFF" to "Branco", "#FACC15" to "Amarelo Cinema", "#38BDF8" to "Ciano", "#4ADE80" to "Verde Neon")
    private val fontFamilies = listOf("sans" to "Sans", "serif" to "Serif", "mono" to "Mono")
    private val opacityChoices = listOf(90, 78, 60, 35, 0)
    private val vadChoices = listOf(180.0 to "Sensivel (180)", 320.0 to "Medio (320)", 550.0 to "Forte (550)", 850.0 to "Alto (850)")
    private val gainChoices = listOf(0.8f, 1.0f, 1.5f, 2.0f, 2.5f)
    private val ttsRateChoices = listOf(0.95f, 1.15f, 1.35f, 1.55f)
    private val hideChoices = listOf(4, 6, 8, 12)

    private val statusReceiver = object : BroadcastReceiver() {
        override fun onReceive(context: Context?, intent: Intent?) {
            val status = intent?.getStringExtra(TranslationService.EXTRA_STATUS) ?: return
            val sub = intent.getStringExtra(TranslationService.EXTRA_SUBTITLE).orEmpty()
            val ram = intent.getLongExtra(TranslationService.EXTRA_RAM_MB, 0L)
            txtLiveBadge.text = status.uppercase()
            txtLiveBadge.setTextColor(
                if (TranslationService.isRunning) Color.parseColor("#22C55E") else Color.parseColor("#F59E0B")
            )
            updateHealthBar(ram)
            if (sub.isNotBlank()) {
                txtPreviewBox.text = sub
                txtLastSubtitle.text = "Fluxo cifrado ativo em tempo real."
            }
        }
    }

    private val projectionLauncher = registerForActivityResult(
        ActivityResultContracts.StartActivityForResult()
    ) { res ->
        if (res.resultCode == Activity.RESULT_OK && res.data != null) {
            launchService(useInternal = true, resultCode = res.resultCode, data = res.data)
        } else {
            Toast.makeText(this, "Captura de audio interno cancelada.", Toast.LENGTH_LONG).show()
        }
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        config = ConfigManager(this)
        vault = SecurityVault(this)
        applyScreenSecurity()
        setContentView(R.layout.activity_main)

        bindViews()
        setupTabs()
        setupActions()

        edtServerUrl.setText(config.serverUrl)
        edtAuthToken.setText(config.authToken)
        selectTab(0)
        refreshUi()
        runAuditAndDisplay()
        findViewById<Button>(R.id.btnStart).requestFocus()
    }

    private fun applyScreenSecurity() {
        if (config.screenProtectFlagSecure) {
            window.setFlags(WindowManager.LayoutParams.FLAG_SECURE, WindowManager.LayoutParams.FLAG_SECURE)
        } else {
            window.clearFlags(WindowManager.LayoutParams.FLAG_SECURE)
        }
    }

    private fun bindViews() {
        txtHealthBar = findViewById(R.id.txtHealthBar)
        txtShieldBadge = findViewById(R.id.txtShieldBadge)
        txtLiveBadge = findViewById(R.id.txtLiveBadge)
        txtPermChecklist = findViewById(R.id.txtPermChecklist)
        txtSecurityReport = findViewById(R.id.txtSecurityReport)
        txtPreviewOrig = findViewById(R.id.txtPreviewOrig)
        txtPreviewBox = findViewById(R.id.txtPreviewBox)
        txtLastSubtitle = findViewById(R.id.txtLastSubtitle)
        edtServerUrl = findViewById(R.id.edtServerUrl)
        edtAuthToken = findViewById(R.id.edtAuthToken)

        tabHome = findViewById(R.id.tabHome)
        tabAudio = findViewById(R.id.tabAudio)
        tabStyle = findViewById(R.id.tabStyle)
        tabSecurity = findViewById(R.id.tabSecurity)
        tabSystem = findViewById(R.id.tabSystem)
        panelHome = findViewById(R.id.panelHome)
        panelAudio = findViewById(R.id.panelAudio)
        panelStyle = findViewById(R.id.panelStyle)
        panelSecurity = findViewById(R.id.panelSecurity)
        panelSystem = findViewById(R.id.panelSystem)

        btnToggleSourceLang = findViewById(R.id.btnToggleSourceLang)
        btnToggleTargetLang = findViewById(R.id.btnToggleTargetLang)
        btnToggleAudioSource = findViewById(R.id.btnToggleAudioSource)
        btnToggleHighPass = findViewById(R.id.btnToggleHighPass)
        btnToggleVad = findViewById(R.id.btnToggleVad)
        btnToggleGain = findViewById(R.id.btnToggleGain)
        btnToggleTts = findViewById(R.id.btnToggleTts)
        btnToggleTtsRate = findViewById(R.id.btnToggleTtsRate)

        btnToggleBilingual = findViewById(R.id.btnToggleBilingual)
        btnTogglePosition = findViewById(R.id.btnTogglePosition)
        btnToggleColor = findViewById(R.id.btnToggleColor)
        btnToggleOpacity = findViewById(R.id.btnToggleOpacity)
        btnToggleFontFamily = findViewById(R.id.btnToggleFontFamily)
        btnToggleAutoHide = findViewById(R.id.btnToggleAutoHide)

        btnToggleE2ee = findViewById(R.id.btnToggleE2ee)
        btnToggleLanOnly = findViewById(R.id.btnToggleLanOnly)
        btnToggleScreenProtect = findViewById(R.id.btnToggleScreenProtect)
        btnToggleZeroLog = findViewById(R.id.btnToggleZeroLog)

        btnToggleEcoMode = findViewById(R.id.btnToggleEcoMode)
        btnToggleBoot = findViewById(R.id.btnToggleBoot)
    }

    private fun setupTabs() {
        tabHome.setOnClickListener { selectTab(0) }
        tabAudio.setOnClickListener { selectTab(1) }
        tabStyle.setOnClickListener { selectTab(2) }
        tabSecurity.setOnClickListener { selectTab(3); runAuditAndDisplay() }
        tabSystem.setOnClickListener { selectTab(4) }
    }

    private fun selectTab(index: Int) {
        val tabs = listOf(tabHome, tabAudio, tabStyle, tabSecurity, tabSystem)
        val panels = listOf(panelHome, panelAudio, panelStyle, panelSecurity, panelSystem)
        tabs.forEachIndexed { i, btn -> btn.isSelected = (i == index) }
        panels.forEachIndexed { i, v -> v.visibility = if (i == index) View.VISIBLE else View.GONE }
    }

    private fun setupActions() {
        findViewById<Button>(R.id.btnDiscover).setOnClickListener {
            Toast.makeText(this, "Buscando servidor IA na LAN...", Toast.LENGTH_SHORT).show()
            uiScope.launch {
                val found = ServerDiscovery.discoverServerUrl()
                if (found != null) {
                    config.serverUrl = found
                    edtServerUrl.setText(found)
                    Toast.makeText(this@MainActivity, "Servidor LAN encontrado: $found", Toast.LENGTH_LONG).show()
                } else {
                    Toast.makeText(this@MainActivity, "Servidor nao localizado. Inicie server.py no PC.", Toast.LENGTH_LONG).show()
                }
            }
        }

        findViewById<Button>(R.id.btnTestOverlay).setOnClickListener {
            if (!Settings.canDrawOverlays(this)) {
                Toast.makeText(this, "Rode o script ADB para liberar SYSTEM_ALERT_WINDOW.", Toast.LENGTH_LONG).show()
                return@setOnClickListener
            }
            val demo = SubtitleOverlay(this)
            demo.show(config)
            demo.updateSubtitle(
                translated = "Legenda Blindada v6.0 ativa na Philco 40!",
                original = "AES-256-GCM encrypted subtitle ready",
                bilingual = config.bilingualMode,
                ttlMs = 3500L
            )
        }

        btnToggleSourceLang.setOnClickListener {
            val idx = sourceLangs.indexOfFirst { it.first == config.sourceLang }.coerceAtLeast(0)
            config.sourceLang = sourceLangs[(idx + 1) % sourceLangs.size].first
            notifyServiceRefresh()
        }
        btnToggleTargetLang.setOnClickListener {
            val idx = targetLangs.indexOfFirst { it.first == config.targetLang }.coerceAtLeast(0)
            config.targetLang = targetLangs[(idx + 1) % targetLangs.size].first
            notifyServiceRefresh()
        }
        btnToggleAudioSource.setOnClickListener {
            if (Build.VERSION.SDK_INT < Build.VERSION_CODES.Q) {
                config.useInternalAudio = false
                Toast.makeText(this, "Android 9 detectado: usando Microfone.", Toast.LENGTH_SHORT).show()
            } else {
                config.useInternalAudio = !config.useInternalAudio
            }
            refreshUi()
        }
        btnToggleHighPass.setOnClickListener { config.highPassFilter = !config.highPassFilter; notifyServiceRefresh() }
        btnToggleVad.setOnClickListener {
            val idx = vadChoices.indexOfFirst { it.first == config.vadThreshold }.let { if (it < 0) 0 else it }
            config.vadThreshold = vadChoices[(idx + 1) % vadChoices.size].first
            notifyServiceRefresh()
        }
        btnToggleGain.setOnClickListener {
            val idx = gainChoices.indexOf(config.audioGain).let { if (it < 0) 1 else it }
            config.audioGain = gainChoices[(idx + 1) % gainChoices.size]
            notifyServiceRefresh()
        }
        btnToggleTts.setOnClickListener { config.ttsEnabled = !config.ttsEnabled; notifyServiceRefresh() }
        btnToggleTtsRate.setOnClickListener {
            val idx = ttsRateChoices.indexOf(config.ttsRate).let { if (it < 0) 1 else it }
            config.ttsRate = ttsRateChoices[(idx + 1) % ttsRateChoices.size]
            notifyServiceRefresh()
        }

        btnToggleBilingual.setOnClickListener { config.bilingualMode = !config.bilingualMode; notifyServiceRefresh() }
        btnTogglePosition.setOnClickListener { config.position = if (config.position == "bottom") "top" else "bottom"; notifyServiceRefresh() }
        btnToggleColor.setOnClickListener {
            val idx = colorChoices.indexOfFirst { it.first.equals(config.textColorHex, true) }.coerceAtLeast(0)
            config.textColorHex = colorChoices[(idx + 1) % colorChoices.size].first
            notifyServiceRefresh()
        }
        btnToggleOpacity.setOnClickListener {
            val idx = opacityChoices.indexOf(config.bgOpacityPct).let { if (it < 0) 0 else it }
            config.bgOpacityPct = opacityChoices[(idx + 1) % opacityChoices.size]
            notifyServiceRefresh()
        }
        findViewById<Button>(R.id.btnFontDown).setOnClickListener { config.fontSizeSp -= 2f; notifyServiceRefresh() }
        findViewById<Button>(R.id.btnFontUp).setOnClickListener { config.fontSizeSp += 2f; notifyServiceRefresh() }
        findViewById<Button>(R.id.btnPosDown).setOnClickListener { config.yOffsetPx -= 16; notifyServiceRefresh() }
        findViewById<Button>(R.id.btnPosUp).setOnClickListener { config.yOffsetPx += 16; notifyServiceRefresh() }
        btnToggleFontFamily.setOnClickListener {
            val idx = fontFamilies.indexOfFirst { it.first == config.fontFamily }.coerceAtLeast(0)
            config.fontFamily = fontFamilies[(idx + 1) % fontFamilies.size].first
            notifyServiceRefresh()
        }
        btnToggleAutoHide.setOnClickListener {
            val idx = hideChoices.indexOf(config.autoHideSec).let { if (it < 0) 1 else it }
            config.autoHideSec = hideChoices[(idx + 1) % hideChoices.size]
            notifyServiceRefresh()
        }

        // Controles da Aba Seguranca
        btnToggleE2ee.setOnClickListener { config.e2eeEnabled = !config.e2eeEnabled; notifyServiceRefresh(); runAuditAndDisplay() }
        btnToggleLanOnly.setOnClickListener { config.lanOnlyEnforced = !config.lanOnlyEnforced; refreshUi(); runAuditAndDisplay() }
        btnToggleScreenProtect.setOnClickListener {
            config.screenProtectFlagSecure = !config.screenProtectFlagSecure
            applyScreenSecurity()
            refreshUi()
        }
        btnToggleZeroLog.setOnClickListener { config.zeroLogPrivacy = !config.zeroLogPrivacy; notifyServiceRefresh() }
        findViewById<Button>(R.id.btnRunSecurityAudit).setOnClickListener { runAuditAndDisplay() }

        // Presets
        findViewById<Button>(R.id.btnPresetAnime).setOnClickListener { config.applyPreset("anime"); notifyServiceRefresh() }
        findViewById<Button>(R.id.btnPresetYoutube).setOnClickListener { config.applyPreset("youtube"); notifyServiceRefresh() }
        findViewById<Button>(R.id.btnPresetCinema).setOnClickListener { config.applyPreset("cinema"); notifyServiceRefresh() }
        btnToggleEcoMode.setOnClickListener { config.ecoRamMode = !config.ecoRamMode; notifyServiceRefresh() }
        btnToggleBoot.setOnClickListener { config.autoStartBoot = !config.autoStartBoot; refreshUi() }
        findViewById<Button>(R.id.btnResetDefaults).setOnClickListener { config.resetDefaults(); notifyServiceRefresh() }

        findViewById<Button>(R.id.btnStart).setOnClickListener {
            config.serverUrl = edtServerUrl.text.toString()
            config.authToken = edtAuthToken.text.toString()
            if (config.lanOnlyEnforced && !TvSecurityGuard.isPrivateLanWebSocket(config.serverUrl)) {
                Toast.makeText(this, "Bloqueado pela trava LAN-Only: use um IP privado (192.168.x.x / 10.x.x.x).", Toast.LENGTH_LONG).show()
                return@setOnClickListener
            }
            requestStartFlow()
        }
        findViewById<Button>(R.id.btnStop).setOnClickListener {
            startService(Intent(this, TranslationService::class.java).apply { action = "STOP" })
            Toast.makeText(this, "Tradutor encerrado.", Toast.LENGTH_SHORT).show()
            refreshUi()
        }
    }

    private fun runAuditAndDisplay() {
        val audit = TvSecurityGuard.runAudit(this, config, vault)
        txtSecurityReport.text = audit.summary
        txtShieldBadge.text = if (config.e2eeEnabled) "AES-256 • ${audit.score}%" else "SEM E2EE • ${audit.score}%"
    }

    private fun notifyServiceRefresh() {
        refreshUi()
        if (TranslationService.isRunning) {
            startService(Intent(this, TranslationService::class.java).apply { action = "REFRESH_STYLE" })
        }
    }

    private fun refreshUi() {
        val srcLabel = sourceLangs.firstOrNull { it.first == config.sourceLang }?.second ?: config.sourceLang
        val tgtLabel = targetLangs.firstOrNull { it.first == config.targetLang }?.second ?: config.targetLang
        val clrLabel = colorChoices.firstOrNull { it.first.equals(config.textColorHex, true) }?.second ?: config.textColorHex
        val ffLabel = fontFamilies.firstOrNull { it.first == config.fontFamily }?.second ?: "Sans"
        val vadLabel = vadChoices.firstOrNull { it.first == config.vadThreshold }?.second ?: "${config.vadThreshold.toInt()}"

        btnToggleSourceLang.text = "Origem: $srcLabel"
        btnToggleTargetLang.text = "Destino: $tgtLabel"
        btnToggleAudioSource.text = if (config.useInternalAudio) "Audio: Interno (API 29+)" else "Audio: Microfone"
        btnToggleHighPass.text = if (config.highPassFilter) "Anti-Ruido 120Hz: ON" else "Anti-Ruido 120Hz: OFF"
        btnToggleVad.text = "VAD: $vadLabel"
        btnToggleGain.text = "Ganho: ${config.audioGain}x"
        btnToggleTts.text = if (config.ttsEnabled) "Dublagem TTS: ON" else "Dublagem TTS: OFF"
        btnToggleTtsRate.text = "Velocidade TTS: ${config.ttsRate}x"

        btnToggleBilingual.text = if (config.bilingualMode) "Modo: Bilingue (2 linhas)" else "Modo: So Traducao"
        btnTogglePosition.text = if (config.position == "top") "Posicao: Topo" else "Posicao: Base"
        btnToggleColor.text = "Cor: $clrLabel"
        btnToggleOpacity.text = "Fundo: ${config.bgOpacityPct}%"
        btnToggleFontFamily.text = "Tipografia: $ffLabel"
        btnToggleAutoHide.text = "Ocultar: ${config.autoHideSec}s"

        btnToggleE2ee.text = if (config.e2eeEnabled) "E2EE AES-256-GCM: ON" else "E2EE AES-256-GCM: OFF"
        btnToggleLanOnly.text = if (config.lanOnlyEnforced) "Trava Rede Local: ON" else "Trava Rede Local: OFF"
        btnToggleScreenProtect.text = if (config.screenProtectFlagSecure) "Anti-Captura (SECURE): ON" else "Anti-Captura (SECURE): OFF"
        btnToggleZeroLog.text = if (config.zeroLogPrivacy) "Privacidade Zero-Log: ON" else "Privacidade Zero-Log: OFF"

        btnToggleEcoMode.text = if (config.ecoRamMode) "Economia RAM 4GB: ON" else "Economia RAM 4GB: OFF"
        btnToggleBoot.text = if (config.autoStartBoot) "Auto-Boot: ON" else "Auto-Boot: OFF"

        txtPreviewOrig.visibility = if (config.bilingualMode) View.VISIBLE else View.GONE
        txtPreviewBox.textSize = (config.fontSizeSp * 0.72f).coerceIn(12f, 24f)
        txtPreviewBox.typeface = when (config.fontFamily) {
            "serif" -> Typeface.create(Typeface.SERIF, Typeface.BOLD)
            "mono" -> Typeface.create(Typeface.MONOSPACE, Typeface.BOLD)
            else -> Typeface.create(Typeface.SANS_SERIF, Typeface.BOLD)
        }
        try { txtPreviewBox.setTextColor(Color.parseColor(config.textColorHex)) } catch (_: Exception) {}
        val alphaInt = ((config.bgOpacityPct / 100f) * 255).toInt().coerceIn(0, 245)
        txtPreviewBox.setBackgroundColor(Color.argb(alphaInt, 5, 9, 18))

        val rt = Runtime.getRuntime()
        val ramMb = (rt.totalMemory() - rt.freeMemory()) / (1024 * 1024)
        updateHealthBar(ramMb)
    }

    private fun updateHealthBar(ramMb: Long) {
        val freeMb = try {
            val stat = StatFs(Environment.getDataDirectory().path)
            (stat.availableBlocksLong * stat.blockSizeLong) / (1024 * 1024)
        } catch (_: Exception) { 0L }
        val overlayOk = Settings.canDrawOverlays(this)
        val micOk = ContextCompat.checkSelfPermission(this, Manifest.permission.RECORD_AUDIO) == PackageManager.PERMISSION_GRANTED
        val adbOn = TvSecurityGuard.isAdbEnabled(this)

        txtHealthBar.text = "Android API ${Build.VERSION.SDK_INT} | RAM App: ${ramMb} MB | Livre (4GB): ${freeMb} MB | Keystore: ${if (vault.isHardwareKeystoreReady()) "OK" else "SW"}"
        txtPermChecklist.text = "Checklist: Overlay [${if (overlayOk) "OK" else "LIBERAR ADB"}] • Audio [${if (micOk) "OK" else "PEDIR"}] • ADB [${if (adbOn) "LIGADO - DESATIVE APOS INSTALAR" else "FECHADO (SEGURO)"}]"
    }

    private fun requestStartFlow() {
        if (ContextCompat.checkSelfPermission(this, Manifest.permission.RECORD_AUDIO) != PackageManager.PERMISSION_GRANTED) {
            ActivityCompat.requestPermissions(this, arrayOf(Manifest.permission.RECORD_AUDIO), 100)
            return
        }
        if (config.useInternalAudio && Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {
            val mgr = getSystemService(MEDIA_PROJECTION_SERVICE) as MediaProjectionManager
            projectionLauncher.launch(mgr.createScreenCaptureIntent())
        } else {
            launchService(useInternal = false, resultCode = Activity.RESULT_OK, data = null)
        }
    }

    private fun launchService(useInternal: Boolean, resultCode: Int, data: Intent?) {
        val intent = Intent(this, TranslationService::class.java).apply {
            putExtra("USE_INTERNAL", useInternal)
            putExtra("RESULT_CODE", resultCode)
            if (data != null) putExtra("DATA", data)
        }
        ContextCompat.startForegroundService(this, intent)
        Toast.makeText(this, "TV Tradutor v6 Blindado ativo em 2o plano!", Toast.LENGTH_LONG).show()
        moveTaskToBack(true)
    }

    override fun onStart() {
        super.onStart()
        val filter = IntentFilter(TranslationService.ACTION_STATUS)
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU) {
            registerReceiver(statusReceiver, filter, RECEIVER_NOT_EXPORTED)
        } else {
            registerReceiver(statusReceiver, filter)
        }
        refreshUi()
    }

    override fun onStop() {
        super.onStop()
        try { unregisterReceiver(statusReceiver) } catch (_: Exception) {}
    }

    override fun onDestroy() {
        uiScope.cancel()
        super.onDestroy()
    }
}
