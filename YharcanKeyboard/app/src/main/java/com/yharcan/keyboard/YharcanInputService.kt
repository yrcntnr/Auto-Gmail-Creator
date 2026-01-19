package com.yharcan.keyboard

import android.inputmethodservice.InputMethodService
import android.view.View
import android.view.LayoutInflater
import android.view.ViewGroup
import android.widget.Button
import android.widget.LinearLayout
import android.widget.TextView
import android.view.inputmethod.InputConnection
import android.view.inputmethod.EditorInfo
import android.widget.ImageButton

class YharcanInputService : InputMethodService(), T9Engine.T9Listener {

    private lateinit var t9Engine: T9Engine
    private lateinit var predictionContainer: LinearLayout
    private var isT9Mode = true
    private var currentLayoutView: View? = null
    private var currentCandidates: List<String> = emptyList()

    override fun onCreate() {
        super.onCreate()
        t9Engine = T9Engine(this)
        t9Engine.listener = this
    }

    override fun onCreateInputView(): View {
        return setKeyboardLayout(isT9Mode)
    }

    private fun setKeyboardLayout(t9: Boolean): View {
        isT9Mode = t9
        val layoutId = if (t9) R.layout.layout_keyboard_t9 else R.layout.layout_keyboard_qwerty
        val view = layoutInflater.inflate(layoutId, null)
        currentLayoutView = view

        setupKeys(view)

        // Find prediction container
        predictionContainer = view.findViewById(R.id.candidate_container)

        return view
    }

    private fun setupKeys(parent: View) {
        if (parent is ViewGroup) {
            for (i in 0 until parent.childCount) {
                val child = parent.getChildAt(i)
                if (child is ViewGroup) {
                    setupKeys(child) // Recursively find buttons
                } else if (child is View && child.tag != null) {
                    child.setOnClickListener { handleKeyClick(it.tag.toString()) }
                }
            }
        }
    }

    private fun handleKeyClick(tag: String) {
        val inputConnection = currentInputConnection ?: return

        when (tag) {
            "mode" -> {
                setInputView(setKeyboardLayout(!isT9Mode))
            }
            "settings" -> {
                // Launch Settings Activity
                val intent = android.content.Intent(this, SettingsActivity::class.java)
                intent.addFlags(android.content.Intent.FLAG_ACTIVITY_NEW_TASK)
                startActivity(intent)
            }
            "hide" -> {
                requestHideSelf(0)
            }
            "backspace" -> {
                if (isT9Mode) {
                    if (!t9Engine.backspace()) {
                         inputConnection.deleteSurroundingText(1, 0)
                    }
                } else {
                    inputConnection.deleteSurroundingText(1, 0)
                }
            }
            "space" -> {
                if (isT9Mode && t9Engine.hasPendingInput()) {
                    // Commit current best candidate
                    val best = currentCandidates.firstOrNull()
                    if (best != null) {
                        inputConnection.commitText(best, 1)
                    }
                }
                inputConnection.commitText(" ", 1)
                t9Engine.clear()
            }
            "enter" -> {
                 inputConnection.sendKeyEvent(android.view.KeyEvent(android.view.KeyEvent.ACTION_DOWN, android.view.KeyEvent.KEYCODE_ENTER))
                 t9Engine.clear()
            }
            else -> {
                if (isT9Mode) {
                    if (tag.length == 1 && tag[0].isDigit()) {
                        t9Engine.handleKey(tag[0])
                    } else if (tag == "0") {
                         inputConnection.commitText(" ", 1)
                         t9Engine.clear()
                    }
                } else {
                    // QWERTY mode - direct commit
                    val text = if (tag.length == 1) tag else "" // Handle shift/etc later
                    if (text.isNotEmpty()) inputConnection.commitText(text, 1)
                }
            }
        }
    }

    // T9Listener Implementation
    override fun onCandidatesUpdated(candidates: List<String>) {
        currentCandidates = candidates
        if (!::predictionContainer.isInitialized) return

        predictionContainer.removeAllViews()

        for (word in candidates) {
            val chip = Button(this)
            chip.text = word
            chip.setOnClickListener {
                t9Engine.selectCandidate(word)
                // Learn it? Already in dict if it's a candidate, but maybe frequency update
            }
            predictionContainer.addView(chip)
        }
    }

    override fun onTextCommitted(text: String) {
        currentInputConnection?.commitText(text, 1)
    }

    override fun onSequenceUpdated(sequence: String) {
        // Optional: Show the raw sequence somewhere if needed
    }
}
