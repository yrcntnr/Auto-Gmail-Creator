package com.yharcan.keyboard

import android.os.Bundle
import android.widget.Button
import android.widget.TextView
import android.widget.Toast
import androidx.appcompat.app.AppCompatActivity

class SettingsActivity : AppCompatActivity() {

    private lateinit var userManager: UserManager
    private lateinit var premiumManager: PremiumManager

    private lateinit var tvPremiumStatus: TextView
    private lateinit var tvAccountStatus: TextView
    private lateinit var btnUpgrade: Button
    private lateinit var btnLogin: Button

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_settings)

        userManager = UserManager(this)
        premiumManager = PremiumManager(this)

        tvPremiumStatus = findViewById(R.id.tv_premium_status)
        tvAccountStatus = findViewById(R.id.tv_account_status)
        btnUpgrade = findViewById(R.id.btn_upgrade)
        btnLogin = findViewById(R.id.btn_login)

        setupListeners()
        updateUI()
    }

    private fun setupListeners() {
        btnUpgrade.setOnClickListener {
            if (!premiumManager.hasPurchased()) {
                premiumManager.purchasePremium()
                Toast.makeText(this, "Premium Purchased (Mock)!", Toast.LENGTH_SHORT).show()
                updateUI()
            } else {
                Toast.makeText(this, "Already Premium!", Toast.LENGTH_SHORT).show()
            }
        }

        btnLogin.setOnClickListener {
            if (!userManager.isLoggedIn()) {
                // Mock login flow
                if (userManager.login("user@example.com", "password123")) {
                    Toast.makeText(this, "Logged In Successfully!", Toast.LENGTH_SHORT).show()
                    updateUI()
                }
            } else {
                userManager.logout()
                Toast.makeText(this, "Logged Out", Toast.LENGTH_SHORT).show()
                updateUI()
            }
        }
    }

    private fun updateUI() {
        // Update Premium UI
        if (premiumManager.hasPurchased()) {
            tvPremiumStatus.text = getString(R.string.premium_active)
            btnUpgrade.isEnabled = false
            btnUpgrade.text = "Unlocked"
        } else {
            val remaining = premiumManager.getTrialTimeRemaining()
            if (remaining > 0) {
                val hours = remaining / (1000 * 60 * 60)
                tvPremiumStatus.text = getString(R.string.trial_active) + " ($hours hours left)"
            } else {
                tvPremiumStatus.text = getString(R.string.trial_expired)
            }
            btnUpgrade.isEnabled = true
            btnUpgrade.text = getString(R.string.btn_upgrade)
        }

        // Update Account UI
        if (userManager.isLoggedIn()) {
            tvAccountStatus.text = "Logged in as: " + userManager.getUserEmail()
            btnLogin.text = "Logout"
        } else {
            tvAccountStatus.text = "Not Logged In"
            btnLogin.text = getString(R.string.btn_login)
        }
    }
}
