import 'package:flutter/material.dart';

void main() => runApp(const BossStarter());
class BossStarter extends StatelessWidget { const BossStarter({super.key});
  @override Widget build(BuildContext context) => MaterialApp(home: Scaffold(appBar: AppBar(title: const Text('BOSS AI Workflow')), body: const Padding(padding: EdgeInsets.all(24), child: WorkflowForm())));
}
class WorkflowForm extends StatefulWidget { const WorkflowForm({super.key}); @override State<WorkflowForm> createState() => _WorkflowFormState(); }
class _WorkflowFormState extends State<WorkflowForm> { final task = TextEditingController(); String status = 'Backend integration required.';
  @override void dispose() { task.dispose(); super.dispose(); }
  @override Widget build(BuildContext context) => Column(children: [TextField(controller: task, decoration: const InputDecoration(labelText: 'Task')), const SizedBox(height: 12), ElevatedButton(onPressed: () => setState(() => status = task.text.trim().isEmpty ? 'Enter a task first.' : 'Queued locally; connect your backend.'), child: const Text('Prepare task')), Text(status)]);
}
