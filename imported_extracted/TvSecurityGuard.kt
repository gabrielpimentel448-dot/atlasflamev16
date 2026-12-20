package com.tvtradutor.lite

import android.content.Context
import android.provider.Settings
import java.io.File
import java.net.InetAddress
import java.net.URI

data class TvAuditResult(
    val score: Int,
    val adbEnabled: Boolean,
    val proxyDetected: Boolean,
    val suBinaryFound: Boolean,
    val lanUrlValid: Boolean,
    val summary: String
)

/**
 * Guardiao Defensivo da Android TV:
 * - Audita Depuracao USB/ADB (alerta para fechar porta 5555 apos instalacao)
 * - Detecta proxy HTTP suspeito / potencial MITM na rede Wi-Fi
 * - Verifica se o endpoint configurado pertence a rede privada RFC1918 (bloqueia vazamento externo)
 * - Detecta sinais de root/su nao autorizado na TV
 */
object TvSecurityGuard {

    fun isPrivateLanWebSocket(url: String): Boolean {
        return try {
            val uri = URI(url.trim())
            val scheme = uri.scheme?.lowercase() ?: return false
            if (scheme != "ws" && scheme != "wss") return false
            val host = uri.host ?: return false
            if (host == "localhost" || host == "127.0.0.1") return true
            if (host.startsWith("192.168.") || host.startsWith("10.")) return true
            if (host.startsWith("172.")) {
                val second = host.split(".").getOrNull(1)?.toIntOrNull() ?: -1
                if (second in 16..31) return true
            }
            val addr = InetAddress.getByName(host)
            addr.isSiteLocalAddress || addr.isLoopbackAddress
        } catch (_: Exception) {
            false
        }
    }

    fun isAdbEnabled(context: Context): Boolean {
        return try {
            Settings.Global.getInt(context.contentResolver, Settings.Global.ADB_ENABLED, 0) == 1
        } catch (_: Exception) {
            false
        }
    }

    fun isHttpProxyConfigured(): Boolean {
        val host = System.getProperty("http.proxyHost") ?: System.getProperty("https.proxyHost")
        return !host.isNullOrBlank()
    }

    fun hasSuBinary(): Boolean {
        val paths = listOf("/system/bin/su", "/system/xbin/su", "/sbin/su", "/su/bin/su")
        return paths.any { File(it).exists() }
    }

    fun runAudit(context: Context, config: ConfigManager, vault: SecurityVault): TvAuditResult {
        val adb = isAdbEnabled(context)
        val proxy = isHttpProxyConfigured()
        val su = hasSuBinary()
        val lanOk = isPrivateLanWebSocket(config.serverUrl)
        val ksOk = vault.isHardwareKeystoreReady()

        var score = 100
        val notes = mutableListOf<String>()

        if (adb) {
            score -= 20
            notes.add("ALERTA: ADB ativo (desative apos instalar)")
        } else {
            notes.add("ADB fechado (OK)")
        }
        if (proxy) {
            score -= 25
            notes.add("ALERTA: Proxy de rede detectado")
        }
        if (su) {
            score -= 20
            notes.add("AVISO: Binario su/root presente")
        }
        if (!config.e2eeEnabled) {
            score -= 20
            notes.add("E2EE desligado")
        } else {
            notes.add("AES-256-GCM ativo")
        }
        if (config.lanOnlyEnforced && !lanOk) {
            score -= 15
            notes.add("URL fora da LAN")
        }
        if (ksOk) notes.add("Keystore OK")

        val finalScore = score.coerceIn(0, 100)
        return TvAuditResult(
            score = finalScore,
            adbEnabled = adb,
            proxyDetected = proxy,
            suBinaryFound = su,
            lanUrlValid = lanOk,
            summary = "Score $finalScore/100 • ${notes.joinToString(" | ")}"
        )
    }
}
