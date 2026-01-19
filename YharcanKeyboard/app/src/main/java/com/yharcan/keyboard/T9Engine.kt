package com.yharcan.keyboard

import android.content.Context

class T9Engine(context: Context) {

    private val dictionaryManager = DictionaryManager(context)
    private val currentSequence = StringBuilder()

    // Listener to notify UI of updates
    interface T9Listener {
        fun onCandidatesUpdated(candidates: List<String>)
        fun onTextCommitted(text: String)
        fun onSequenceUpdated(sequence: String)
    }

    var listener: T9Listener? = null

    fun handleKey(digit: Char) {
        if (digit in '0'..'9') {
            currentSequence.append(digit)
            updateCandidates()
        }
    }

    fun backspace(): Boolean {
        if (currentSequence.isNotEmpty()) {
            currentSequence.deleteCharAt(currentSequence.length - 1)
            if (currentSequence.isEmpty()) {
                listener?.onCandidatesUpdated(emptyList())
                listener?.onSequenceUpdated("")
            } else {
                updateCandidates()
            }
            return true // Consumed
        }
        return false // Not consumed (let system handle, e.g. delete previous word)
    }

    fun clear() {
        currentSequence.setLength(0)
        listener?.onCandidatesUpdated(emptyList())
        listener?.onSequenceUpdated("")
    }

    fun hasPendingInput(): Boolean {
        return currentSequence.isNotEmpty()
    }

    private fun updateCandidates() {
        val seq = currentSequence.toString()
        val candidates = dictionaryManager.getSuggestions(seq)

        // If no dictionary match, show the raw digits or exact char matches if we implemented "Abc" cycling manually without dict
        // For this MVP, we just return what the dictionary says.
        // If empty, maybe show the digit sequence itself as a fallback.
        if (candidates.isEmpty()) {
             listener?.onCandidatesUpdated(listOf(seq)) // Fallback
        } else {
            listener?.onCandidatesUpdated(candidates)
        }
        listener?.onSequenceUpdated(seq)
    }

    fun selectCandidate(candidate: String) {
        commit(candidate)
    }

    fun commit(text: String) {
        listener?.onTextCommitted(text)
        clear()
    }

    // Helper to add a new word learned from user
    fun learnWord(word: String) {
        dictionaryManager.addWord(word)
    }
}
