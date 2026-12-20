package com.atlasflame.tv

import android.app.Activity
import android.app.AlertDialog
import android.content.Intent
import android.graphics.Color
import android.media.projection.MediaProjectionManager
import android.net.Uri
import android.os.Bundle
import android.text.InputType
import android.widget.EditText
import android.widget.Toast
import android.webkit.JsPromptResult
import android.webkit.WebChromeClient
import android.webkit.WebView
import android.webkit.WebResourceRequest
import android.webkit.WebViewClient
import java.net.InetAddress
import org.json.JSONObject

class MainActivity : Activity() {
    private val REQ_MEDIA_PROJECTION = 1001
    private lateinit var webView: WebView
    private var allowedUiOrigin: Uri? = null
    private var serverAccessToken = ""

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        webView = WebView(this)
        webView.settings.javaScriptEnabled = true
        webView.settings.domStorageEnabled = true
        webView.setBackgroundColor(Color.parseColor("#02050d"))
        webView.webViewClient = object : WebViewClient() {
            override fun shouldOverrideUrlLoading(
                view: WebView?,
                request: WebResourceRequest,
            ): Boolean = !isTrustedUiOrigin(request.url)

            override fun onPageFinished(view: WebView?, url: String?) {
                injectAccessToken(view, url)
            }
        }
        webView.webChromeClient = object : WebChromeClient() {
            override fun onJsPrompt(
                view: WebView?,
                url: String?,
                message: String?,
                defaultValue: String?,
                result: JsPromptResult?,
            ): Boolean {
                if (!isTrustedUiOrigin(Uri.parse(url.orEmpty()))) {
                    result?.cancel()
                    return true
                }
                val tokenInput = EditText(this@MainActivity).apply {
                    inputType = InputType.TYPE_CLASS_TEXT or InputType.TYPE_TEXT_VARIATION_PASSWORD
                    setText(defaultValue.orEmpty())
                }

                private fun isTrustedUiOrigin(uri: Uri): Boolean {
                    val trusted = allowedUiOrigin ?: return false
                    return uri.scheme == trusted.scheme &&
                        uri.host == trusted.host &&
                        uri.port == trusted.port
                }
                AlertDialog.Builder(this@MainActivity)
                    .setTitle("Atlas Flame")
                    .setMessage(message)
                    .setView(tokenInput)
                    .setPositiveButton("Continuar") { _, _ -> result?.confirm(tokenInput.text.toString()) }
                    .setNegativeButton("Cancelar") { _, _ -> result?.cancel() }
                    .setOnCancelListener { result?.cancel() }
                    .show()
                return true
            }
        }
        setContentView(webView)

        val savedUrl = getPreferences(MODE_PRIVATE).getString("atlas_server_url", null)
        if (savedUrl.isNullOrBlank()) {
            promptForServerUrl()
        } else {
            promptForAccessToken(savedUrl)
        }
    }

    private fun promptForServerUrl() {
        val input = EditText(this).apply {
            hint = "http://IP_DO_TERMUX:8080/"
            inputType = InputType.TYPE_CLASS_TEXT or InputType.TYPE_TEXT_VARIATION_URI
        }
        AlertDialog.Builder(this)
            .setTitle("Servidor Atlas Flame")
            .setMessage("Informe o IP LAN do dispositivo Termux e a porta da interface.")
            .setView(input)
            .setPositiveButton("Conectar") { _, _ ->
                val url = normalizeServerUrl(input.text.toString())
                if (url == null) {
                    Toast.makeText(this, "URL HTTP(S) inválida", Toast.LENGTH_LONG).show()
                    promptForServerUrl()
                } else {
                    getPreferences(MODE_PRIVATE).edit().putString("atlas_server_url", url).apply()
                    promptForAccessToken(url)
                }
            }
            .setNegativeButton("Cancelar", null)
            .setCancelable(false)
            .show()
    }

    private fun normalizeServerUrl(value: String): String? {
        val uri = Uri.parse(value.trim())
        val host = uri.host?.takeIf { it.isNotBlank() } ?: return null
        if (uri.scheme !in setOf("http", "https")) return null
        if (uri.userInfo != null || uri.query != null || uri.fragment != null) return null
        if (uri.port != -1 && uri.port !in 1..65535) return null
        val octets = host.split(".").map { it.toIntOrNull() ?: return null }
        if (octets.size != 4 || octets.any { it !in 0..255 }) return null
        val address = InetAddress.getByAddress(ByteArray(4) { octets[it].toByte() })
        if (!address.isSiteLocalAddress) return null
        return value.trim().trimEnd('/') + "/"
    }

    private fun promptForAccessToken(url: String) {
        val input = EditText(this).apply {
            hint = "Token gerado no Termux"
            inputType = InputType.TYPE_CLASS_TEXT or InputType.TYPE_TEXT_VARIATION_PASSWORD
        }
        AlertDialog.Builder(this)
            .setTitle("Autenticação Atlas")
            .setMessage("Informe o ATLAS_ACCESS_TOKEN configurado no Termux.")
            .setView(input)
            .setPositiveButton("Conectar") { _, _ ->
                val token = input.text.toString()
                if (token.length < 24) {
                    Toast.makeText(this, "Token inválido (mínimo 24 caracteres)", Toast.LENGTH_LONG).show()
                    promptForAccessToken(url)
                } else {
                    connectToServer(url, token)
                }
            }
            .setNegativeButton("Cancelar", null)
            .setCancelable(false)
            .show()
    }

    private fun connectToServer(url: String, token: String) {
        allowedUiOrigin = Uri.parse(url)
        serverAccessToken = token
        webView.loadUrl(url, mapOf("X-Atlas-Key" to token))
        val mpm = getSystemService(MEDIA_PROJECTION_SERVICE) as MediaProjectionManager
        startActivityForResult(mpm.createScreenCaptureIntent(), REQ_MEDIA_PROJECTION)
    }

    private fun injectAccessToken(view: WebView?, url: String?) {
        if (url != null && isTrustedUiOrigin(Uri.parse(url))) {
            view?.evaluateJavascript(
                "window.__atlasAccessToken = ${JSONObject.quote(serverAccessToken)};",
                null,
            )
        }
    }

    override fun onActivityResult(requestCode: Int, resultCode: Int, data: Intent?) {
        super.onActivityResult(requestCode, resultCode, data)
        if (requestCode == REQ_MEDIA_PROJECTION && resultCode == RESULT_OK && data != null) {
            val svc = Intent(this, TranslationBackgroundService::class.java).apply {
                putExtra("RESULT_CODE", resultCode)
                putExtra("RESULT_DATA", data)
            }
            startForegroundService(svc)
        }
    }
}
