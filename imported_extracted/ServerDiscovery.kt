package com.tvtradutor.lite

import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import org.json.JSONObject
import java.net.DatagramPacket
import java.net.DatagramSocket
import java.net.InetAddress

object ServerDiscovery {
    private const val DISCOVERY_PORT = 8767
    private const val PROBE_MSG = "TV_TRADUTOR_DISCOVER_V5"

    suspend fun discoverServerUrl(timeoutMs: Int = 2500): String? = withContext(Dispatchers.IO) {
        var socket: DatagramSocket? = null
        try {
            socket = DatagramSocket().apply {
                broadcast = true
                soTimeout = timeoutMs
            }
            val sendData = PROBE_MSG.toByteArray(Charsets.UTF_8)
            val packet = DatagramPacket(
                sendData,
                sendData.size,
                InetAddress.getByName("255.255.255.255"),
                DISCOVERY_PORT
            )
            socket.send(packet)

            val recvBuf = ByteArray(1024)
            val recvPacket = DatagramPacket(recvBuf, recvBuf.size)
            socket.receive(recvPacket)

            val payload = String(recvPacket.data, 0, recvPacket.length, Charsets.UTF_8)
            val json = JSONObject(payload)
            val wsPort = json.optInt("ws_port", 8765)
            val tls = json.optBoolean("tls", false)
            val ip = json.optString("ip").ifBlank { recvPacket.address.hostAddress }
            val scheme = if (tls) "wss" else "ws"
            if (!ip.isNullOrBlank()) "$scheme://$ip:$wsPort/tv" else null
        } catch (_: Exception) {
            null
        } finally {
            socket?.close()
        }
    }
}
