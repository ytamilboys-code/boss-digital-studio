package com.example.bossstarter

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.foundation.layout.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) { super.onCreate(savedInstanceState); setContent { StarterScreen() } }
}

@Composable fun StarterScreen() {
    var prompt by remember { mutableStateOf("") }
    var status by remember { mutableStateOf("Ready — connect your own backend.") }
    MaterialTheme { Column(Modifier.fillMaxSize().padding(24.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
        Text("BOSS AI Workflow", style = MaterialTheme.typography.headlineMedium)
        OutlinedTextField(prompt, { prompt = it }, label = { Text("Task") }, modifier = Modifier.fillMaxWidth())
        Button(onClick = { status = if (prompt.isBlank()) "Enter a task first." else "Queued locally; backend integration required." }) { Text("Prepare task") }
        Text(status)
    } }
}
