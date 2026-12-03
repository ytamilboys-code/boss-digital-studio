#!/usr/bin/env python3
"""Build credential-free starter kit archives and service fulfillment briefs."""
import json
import os
import re
import shutil
import zipfile

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PRODUCTS = os.path.join(BASE_DIR, "output", "products")
MEDIA_ROOT = "/data/user/0/ai.antidev/files/home/projects/tamil-ai-media-automation"
MEDIA_FILES = ("scripts/content_engine.py", "scripts/poster_builder.py", "scripts/video_builder.py", "scripts/quality_control.py", "scripts/build_publish_plan.py", "scripts/daily_report.py", "config/categories.json")

def _write(root, name, content):
    path = os.path.join(root, name)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content.rstrip() + "\n")

def _safe_scan(root):
    secret = re.compile(r"(?i)(api[_-]?key|access[_-]?token|client[_-]?secret|password)\s*[:=]\s*['\"]?(?!YOUR_|CHANGE_ME|REPLACE_ME|<|os\.environ)[A-Za-z0-9_./+=-]{12,}")
    for base, _, files in os.walk(root):
        for filename in files:
            path = os.path.join(base, filename)
            with open(path, "r", encoding="utf-8", errors="ignore") as f:
                if secret.search(f.read()):
                    raise ValueError(f"Potential credential found in package: {path}")

def _zip(root, path):
    if os.path.exists(path): os.remove(path)
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for base, _, files in os.walk(root):
            for name in sorted(files):
                full = os.path.join(base, name)
                z.write(full, os.path.relpath(full, os.path.dirname(root)))
    with zipfile.ZipFile(path) as z:
        bad = z.testzip()
        if bad: raise ValueError(f"Corrupt archive member: {bad}")

def build_starter_kits():
    os.makedirs(PRODUCTS, exist_ok=True)
    media = os.path.join(PRODUCTS, "media-automation-starter")
    boss = os.path.join(PRODUCTS, "boss-ai-starter-kit")
    for directory in (media, boss):
        if os.path.isdir(directory): shutil.rmtree(directory)
        os.makedirs(directory)
    _write(media, "README.md", """# Tamil AI Media Automation Starter\n\nCredential-free source starter based on the Tamil AI Media Automation pipeline. Python 3.10+; install dependencies from your own environment as needed. Review each source script before use. This archive excludes rendered client content, account data, tokens, and credentials.\n\n## Included\n- Content manifest pipeline modules (content engine, poster/video builders, QC and reporting)\n- Category configuration\n- A minimal manifest example and setup notes\n\nSet API credentials only through local environment variables or a secrets manager. Never commit them. Publishing adapters require your own platform review and authorization.\n""")
    for rel in MEDIA_FILES:
        src = os.path.join(MEDIA_ROOT, rel)
        if os.path.isfile(src):
            dst = os.path.join(media, rel)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copy2(src, dst)
    _write(media, "examples/manifest.example.json", '{"date":"YYYY-MM-DD","posters":[],"videos":[]}')
    _write(media, ".gitignore", "__pycache__/\n.env\n*.key\n*.pem\nsecrets.json\n")
    _write(boss, "README.md", """# BOSS AI Assistant & Voice Workflow Starter Kit\n\nA credential-free implementation blueprint with runnable UI examples and a handoff checklist. No production application source, signing material, service credentials, or client data is included.\n\n## Structure\n- `android/`: Jetpack Compose starter screen\n- `flutter/`: Flutter starter screen\n- `workflow/`: voice-agent flow and webhook contract\n- `docs/`: setup, security, and release checklists\n\nUse your own provider keys locally. Keep keys out of source control and client builds. Validate privacy, consent, and provider terms before enabling voice capture or external writes.\n""")
    _write(boss, "android/MainActivity.kt", """package com.example.bossstarter\n\nimport android.os.Bundle\nimport androidx.activity.ComponentActivity\nimport androidx.activity.compose.setContent\nimport androidx.compose.foundation.layout.*\nimport androidx.compose.material3.*\nimport androidx.compose.runtime.*\nimport androidx.compose.ui.Modifier\nimport androidx.compose.ui.unit.dp\n\nclass MainActivity : ComponentActivity() {\n    override fun onCreate(savedInstanceState: Bundle?) { super.onCreate(savedInstanceState); setContent { StarterScreen() } }\n}\n\n@Composable fun StarterScreen() {\n    var prompt by remember { mutableStateOf(\"\") }\n    var status by remember { mutableStateOf(\"Ready — connect your own backend.\") }\n    MaterialTheme { Column(Modifier.fillMaxSize().padding(24.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {\n        Text(\"BOSS AI Workflow\", style = MaterialTheme.typography.headlineMedium)\n        OutlinedTextField(prompt, { prompt = it }, label = { Text(\"Task\") }, modifier = Modifier.fillMaxWidth())\n        Button(onClick = { status = if (prompt.isBlank()) \"Enter a task first.\" else \"Queued locally; backend integration required.\" }) { Text(\"Prepare task\") }\n        Text(status)\n    } }\n}\n""")
    _write(boss, "flutter/lib/main.dart", """import 'package:flutter/material.dart';\n\nvoid main() => runApp(const BossStarter());\nclass BossStarter extends StatelessWidget { const BossStarter({super.key});\n  @override Widget build(BuildContext context) => MaterialApp(home: Scaffold(appBar: AppBar(title: const Text('BOSS AI Workflow')), body: const Padding(padding: EdgeInsets.all(24), child: WorkflowForm())));\n}\nclass WorkflowForm extends StatefulWidget { const WorkflowForm({super.key}); @override State<WorkflowForm> createState() => _WorkflowFormState(); }\nclass _WorkflowFormState extends State<WorkflowForm> { final task = TextEditingController(); String status = 'Backend integration required.';\n  @override void dispose() { task.dispose(); super.dispose(); }\n  @override Widget build(BuildContext context) => Column(children: [TextField(controller: task, decoration: const InputDecoration(labelText: 'Task')), const SizedBox(height: 12), ElevatedButton(onPressed: () => setState(() => status = task.text.trim().isEmpty ? 'Enter a task first.' : 'Queued locally; connect your backend.'), child: const Text('Prepare task')), Text(status)]);\n}\n""")
    _write(boss, "workflow/agent_flow.md", """# Voice workflow blueprint\n\n1. Obtain explicit recording consent and show a visible recording state.\n2. Transcribe audio locally or through the provider chosen by the operator.\n3. Parse into a validated intent object (`action`, `fields`, `confidence`).\n4. Ask the user to confirm any booking, ledger, CRM, or financial write.\n5. Call an authenticated backend webhook; return a trace ID and clear result.\n6. Retain only necessary audit metadata and provide a deletion path.\n\nNo live agent endpoint is configured in this starter.\n""")
    _write(boss, "workflow/webhook.schema.json", '{"type":"object","required":["action","fields","request_id"],"properties":{"action":{"type":"string"},"fields":{"type":"object"},"request_id":{"type":"string"},"confirmed_by_user":{"type":"boolean"}}}')
    _write(boss, "docs/release_checklist.md", """# Setup and release checklist\n\n- [ ] Add application IDs and dependencies in your own project.\n- [ ] Store provider credentials in a local secret store; exclude `.env` from commits.\n- [ ] Add authentication, authorization, rate limits, and server-side validation.\n- [ ] Test voice consent, confirmation gates, errors, and data deletion.\n- [ ] Configure signing locally; never distribute signing keys in this starter.\n- [ ] Build and verify your own APK/AAB or Flutter release.\n""")
    _write(boss, ".gitignore", "__pycache__/\n.env\n*.jks\n*.keystore\n*.key\n*.pem\n")
    for root in (media, boss): _safe_scan(root)
    media_zip = os.path.join(PRODUCTS, "media-automation-starter.zip")
    boss_zip = os.path.join(PRODUCTS, "boss-ai-starter-kit.zip")
    _zip(media, media_zip); _zip(boss, boss_zip)
    return {"media": media_zip, "boss": boss_zip}

def build_service_briefs():
    cfg = json.load(open(os.path.join(BASE_DIR, "config", "store_config.json"), encoding="utf-8"))
    root = os.path.join(PRODUCTS, "service_fulfillment")
    os.makedirs(root, exist_ok=True)
    for service in cfg["b2b_services"]:
        slug = service["id"]
        title = service["title_en"]
        content = f"""# {title}\n\nService ID: `{slug}`  \nQuoted price: ₹{service['price_inr']:,}  \nBooking advance: ₹{service['advance_inr']:,}  \nIndicative turnaround: {service['turnaround_days']} days after scope and access are agreed.\n\n## Scope listed in store\n{service['deliverables']}\n\n## Intake checklist\n- Client/business name: ____________________\n- Contact and timezone: ____________________\n- Goals, platforms, and current workflow: ____________________\n- Required integrations and account owner: ____________________\n- Data/privacy constraints and acceptance criteria: ____________________\n\n## Delivery and acceptance\n1. Confirm detailed scope, dependencies, exclusions, and milestones in writing.\n2. Use client-owned accounts; request least-privilege access through approved channels.\n3. Share a staging/demo and record client feedback.\n4. Deliver source/configuration and a setup guide; secrets stay in the client's secret manager.\n5. Obtain written acceptance and close access that is no longer needed.\n\nThis is a fulfillment worksheet, not a completed client-specific service. No signed binaries, configured integrations, or client access are included.\n"""
        _write(root, f"{slug}.md", content)
    return root

if __name__ == "__main__":
    print(json.dumps(build_starter_kits(), indent=2))
    print(build_service_briefs())
