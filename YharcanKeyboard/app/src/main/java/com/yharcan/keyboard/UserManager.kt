package com.yharcan.keyboard

import android.content.Context
import android.content.SharedPreferences

class UserManager(context: Context) {

    private val prefs: SharedPreferences = context.getSharedPreferences("user_prefs", Context.MODE_PRIVATE)

    fun isLoggedIn(): Boolean {
        return prefs.getBoolean("is_logged_in", false)
    }

    fun getUserEmail(): String? {
        return prefs.getString("user_email", null)
    }

    // Mock Login
    fun login(email: String, password: String): Boolean {
        // In real app, call API here
        if (email.isNotEmpty() && password.length > 5) {
            prefs.edit().putBoolean("is_logged_in", true).putString("user_email", email).apply()
            return true
        }
        return false
    }

    fun logout() {
        prefs.edit().clear().apply()
    }
}
