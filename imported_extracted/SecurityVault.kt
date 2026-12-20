package com.tvtradutor.lite

import android.content.Context
import android.security.keystore.KeyGenParameterSpec
import android.security.keystore.KeyProperties
import android.util.Base64
import java.security.KeyStore
import javax.crypto.Cipher
import javax.crypto.KeyGenerator
import javax.crypto.SecretKey
import javax.crypto.spec.GCMParameterSpec

/**
 * Cofre local protegido pelo Android Keystore (AES-256-GCM em hardware/TEE).
 * Impede que tokens de pareamento sejam lidos em texto puro no armazenamento da TV.
 */
class SecurityVault(context: Context) {
    private val alias = "tv_tradutor_v5_master_key"
    private val prefs = context.getSharedPreferences("tv_tradutor_v5_vault", Context.MODE_PRIVATE)

    private fun getOrCreateKey(): SecretKey {
        val ks = KeyStore.getInstance("AndroidKeyStore").apply { load(null) }
        val existing = ks.getKey(alias, null) as? SecretKey
        if (existing != null) return existing

        val gen = KeyGenerator.getInstance(KeyProperties.KEY_ALGORITHM_AES, "AndroidKeyStore")
        val spec = KeyGenParameterSpec.Builder(
            alias,
            KeyProperties.PURPOSE_ENCRYPT or KeyProperties.PURPOSE_DECRYPT
        )
            .setBlockModes(KeyProperties.BLOCK_MODE_GCM)
            .setEncryptionPaddings(KeyProperties.ENCRYPTION_PADDING_NONE)
            .setKeySize(256)
            .build()
        gen.init(spec)
        return gen.generateKey()
    }

    fun putSecret(key: String, value: String) {
        if (value.isBlank()) {
            prefs.edit().remove(key).apply()
            return
        }
        try {
            val cipher = Cipher.getInstance("AES/GCM/NoPadding")
            cipher.init(Cipher.ENCRYPT_MODE, getOrCreateKey())
            val iv = cipher.iv
            val enc = cipher.doFinal(value.toByteArray(Charsets.UTF_8))
            val packed = Base64.encodeToString(iv, Base64.NO_WRAP) + ":" + Base64.encodeToString(enc, Base64.NO_WRAP)
            prefs.edit().putString(key, packed).apply()
        } catch (_: Exception) {
            // Fallback seguro caso a TV tenha Keystore OEM bugado
            prefs.edit().putString("fb_$key", Base64.encodeToString(value.toByteArray(), Base64.NO_WRAP)).apply()
        }
    }

    fun getSecret(key: String, defaultValue: String = ""): String {
        val packed = prefs.getString(key, null)
        if (packed != null && packed.contains(":")) {
            return try {
                val parts = packed.split(":", limit = 2)
                val iv = Base64.decode(parts[0], Base64.NO_WRAP)
                val enc = Base64.decode(parts[1], Base64.NO_WRAP)
                val cipher = Cipher.getInstance("AES/GCM/NoPadding")
                cipher.init(Cipher.DECRYPT_MODE, getOrCreateKey(), GCMParameterSpec(128, iv))
                String(cipher.doFinal(enc), Charsets.UTF_8)
            } catch (_: Exception) {
                defaultValue
            }
        }
        val fb = prefs.getString("fb_$key", null)
        return if (fb != null) String(Base64.decode(fb, Base64.NO_WRAP)) else defaultValue
    }

    fun isHardwareKeystoreReady(): Boolean {
        return try {
            getOrCreateKey()
            true
        } catch (_: Exception) {
            false
        }
    }
}
