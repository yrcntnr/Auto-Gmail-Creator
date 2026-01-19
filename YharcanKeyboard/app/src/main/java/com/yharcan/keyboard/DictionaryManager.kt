package com.yharcan.keyboard

import android.content.Context
import java.util.Locale

class DictionaryManager(private val context: Context) {

    private val root = TrieNode()
    private val charToDigit = HashMap<Char, Char>()

    init {
        setupMappings()
        loadSampleDictionary()
    }

    private fun setupMappings() {
        // Standard T9
        mapChars("abc", '2')
        mapChars("def", '3')
        mapChars("ghi", '4')
        mapChars("jkl", '5')
        mapChars("mno", '6')
        mapChars("pqrs", '7')
        mapChars("tuv", '8')
        mapChars("wxyz", '9')

        // Turkish Specific
        mapChars("ç", '2')
        mapChars("ğ", '4') // Usually on 4
        mapChars("ı", '4') // Usually on 4 with i
        mapChars("i", '4') // English i is on 4
        mapChars("ö", '6')
        mapChars("ş", '7')
        mapChars("ü", '8')

        // Ensure uppercase are handled
        val tempMap = HashMap<Char, Char>()
        for ((k, v) in charToDigit) {
            tempMap[k.uppercaseChar()] = v
        }
        charToDigit.putAll(tempMap)
    }

    private fun mapChars(chars: String, digit: Char) {
        for (c in chars) {
            charToDigit[c] = digit
        }
    }

    private fun loadSampleDictionary() {
        // English
        listOf("the", "hello", "good", "bad", "home", "keyboard", "android", "typing", "fast").forEach { addWord(it) }

        // Turkish
        listOf("merhaba", "nasılsın", "evet", "hayır", "tamam", "güzel", "kötü", "gel", "git", "oldu", "baba", "anne", "çocuk", "okul").forEach { addWord(it) }
    }

    fun addWord(word: String) {
        var node = root
        val sequence = StringBuilder()

        for (char in word) {
            val digit = charToDigit[char] ?: continue // Skip unknown chars
            sequence.append(digit)
            node = node.children.computeIfAbsent(digit) { TrieNode() }
        }

        // Add word to the list at this node
        if (!node.words.contains(word)) {
            node.words.add(word)
        }

        // Sort words by frequency (mocked here by length or simple alpha for now, but usually usage count)
        // In a real app, 'words' would be objects with frequency scores.
        node.words.sort()
    }

    fun getWords(sequence: String): List<String> {
        var node = root
        for (digit in sequence) {
            node = node.children[digit] ?: return emptyList()
        }
        return node.words
    }

    // For predictive or partial matches (not just exact sequence match but prefix)
    // T9 usually expects exact length match for the sequence typed so far
    // But smart suggestions can show longer words.
    fun getSuggestions(sequence: String): List<String> {
        var node = root
        for (digit in sequence) {
            node = node.children[digit] ?: return emptyList()
        }

        val results = ArrayList<String>()
        results.addAll(node.words)

        // DFS to find longer words (predictions)
        collectWords(node, results, 5) // Limit 5 extra
        return results
    }

    private fun collectWords(node: TrieNode, results: ArrayList<String>, limit: Int) {
        if (results.size >= 10) return

        for (child in node.children.values) {
            results.addAll(child.words)
            collectWords(child, results, limit)
        }
    }

    private class TrieNode {
        val children = HashMap<Char, TrieNode>()
        val words = ArrayList<String>() // Words that end at this sequence
    }

    fun getDigitForChar(c: Char): Char? {
        return charToDigit[c]
    }
}
