package com.tvtradutor.lite

import android.util.Base64
import java.nio.ByteBuffer
import java.security.MessageDigest
import java.security.SecureRandom
import javax.crypto.Cipher
import javax.crypto.Mac
import javax.crypto.spec.GCMParameterSpec
import javax.crypto.spec.SecretKeySpec

/**
 * Motor Criptografico Nativo (zero dependencias pesadas -> APK leve para TV 4GB)
 * - Derivacao de chave simetrica AES-256 via SHA-256 com dominio separado
 * - Cifra autenticada AES-256-GCM (confidencialidade + integridade anti-adulteracao)
 * - Autenticacao mutua HMAC-SHA256 com protecao anti-replay
 */
object CryptoEngine {
    private const val GCM_NONCE_SIZE = 12
    private const val GCM_TAG_BITS = 128
    private val secureRandom = SecureRandom()

    fun deriveAesKey(pairingToken: String): ByteArray {
        val md = MessageDigest.getInstance("SHA-256")
        return md.digest("TV_TRADUTOR_V5_AES256::$pairingToken".toByteArray(Charsets.UTF_8))
    }

    fun hmacSha256Hex(secretToken: String, message: String): String {
        val mac = Mac.getInstance("HmacSHA256")
        val keySpec = SecretKeySpec(secretToken.toByteArray(Charsets.UTF_8), "HmacSHA256")
        mac.init(keySpec)
        val raw = mac.doFinal(message.toByteArray(Charsets.UTF_8))
        return raw.joinToString("") { "%02x".format(it) }
    }

    /**
     * Criptografa audio PCM bruto ou bytes arbitrarios em:
     * [4 bytes header "E5GM"] + [12 bytes nonce aleatorio] + [ciphertext + 16 bytes tag GCM]
     */
    fun encryptBinaryFrame(plainBytes: ByteArray, length: Int, aesKey: ByteArray): ByteArray {
        val nonce = ByteArray(GCM_NONCE_SIZE)
        secureRandom.nextBytes(nonce)

        val cipher = Cipher.getInstance("AES/GCM/NoPadding")
        cipher.init(Cipher.ENCRYPT_MODE, SecretKeySpec(aesKey, "AES"), GCMParameterSpec(GCM_TAG_BITS, nonce))
        val encrypted = cipher.doFinal(plainBytes, 0, length)

        val out = ByteBuffer.allocate(4 + GCM_NONCE_SIZE + encrypted.size)
        out.put(byteArrayOf('E'.code.toByte(), '5'.code.toByte(), 'G'.code.toByte(), 'M'.code.toByte()))
        out.put(nonce)
        out.put(encrypted)
        return out.array()
    }

    fun encryptText(plainText: String, aesKey: ByteArray): Pair<String, String> {
        val nonce = ByteArray(GCM_NONCE_SIZE)
        secureRandom.nextBytes(nonce)
        val cipher = Cipher.getInstance("AES/GCM/NoPadding")
        cipher.init(Cipher.ENCRYPT_MODE, SecretKeySpec(aesKey, "AES"), GCMParameterSpec(GCM_TAG_BITS, nonce))
        val encrypted = cipher.doFinal(plainText.toByteArray(Charsets.UTF_8))
        return Pair(
            Base64.encodeToString(nonce, Base64.NO_WRAP),
            Base64.encodeToString(encrypted, Base64.NO_WRAP)
        )
    }

    fun decryptText(nonceB64: String, cipherB64: String, aesKey: ByteArray): String? {
        return try {
            val nonce = Base64.decode(nonceB64, Base64.NO_WRAP)
            val data = Base64.decode(cipherB64, Base64.NO_WRAP)
            val cipher = Cipher.getInstance("AES/GCM/NoPadding")
            cipher.init(Cipher.DECRYPT_MODE, SecretKeySpec(aesKey, "AES"), GCMParameterSpec(GCM_TAG_BITS, nonce))
            String(cipher.doFinal(data), Charsets.UTF_8)
        } catch (_: Exception) {
            null
        }
    }
}
