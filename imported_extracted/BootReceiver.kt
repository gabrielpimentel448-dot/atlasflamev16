package com.tvtradutor.lite

import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import android.os.Build

class BootReceiver : BroadcastReceiver() {
    override fun onReceive(context: Context, intent: Intent) {
        val action = intent.action ?: return
        if (action == Intent.ACTION_BOOT_COMPLETED || action == "android.net.conn.CONNECTIVITY_CHANGE") {
            val cfg = ConfigManager(context)
            if (cfg.autoStartBoot || cfg.alwaysOnWifiAi) {
                val svc = Intent(context, TranslationService::class.java)
                if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
                    context.startForegroundService(svc)
                } else {
                    context.startService(svc)
                }
                if (action == Intent.ACTION_BOOT_COMPLETED) {
                    val launch = Intent(context, MainActivity::class.java).apply {
                        addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
                    }
                    context.startActivity(launch)
                }
            }
        }
    }
}
