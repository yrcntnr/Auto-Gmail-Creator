package com.yharcan.keyboard

import android.content.Context
import android.content.SharedPreferences

class PremiumManager(context: Context) {

    private val prefs: SharedPreferences = context.getSharedPreferences("premium_prefs", Context.MODE_PRIVATE)
    private val TRIAL_DURATION_MS = 24 * 60 * 60 * 1000L // 24 Hours

    init {
        // Initialize first launch time if not present
        if (!prefs.contains("first_launch_time")) {
            prefs.edit().putLong("first_launch_time", System.currentTimeMillis()).apply()
        }
    }

    fun isPremium(): Boolean {
        if (hasPurchased()) return true

        // Check trial
        val firstLaunch = prefs.getLong("first_launch_time", 0)
        val now = System.currentTimeMillis()
        return (now - firstLaunch) < TRIAL_DURATION_MS
    }

    fun hasPurchased(): Boolean {
        return prefs.getBoolean("is_purchased", false)
    }

    fun purchasePremium() {
        // Connect to Google Play Billing Client here
        // For mock:
        prefs.edit().putBoolean("is_purchased", true).apply()
    }

    fun getTrialTimeRemaining(): Long {
        val firstLaunch = prefs.getLong("first_launch_time", 0)
        val now = System.currentTimeMillis()
        val elapsed = now - firstLaunch
        return if (elapsed < TRIAL_DURATION_MS) TRIAL_DURATION_MS - elapsed else 0
    }
}
