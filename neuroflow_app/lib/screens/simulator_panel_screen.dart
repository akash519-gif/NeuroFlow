import 'package:flutter/material.dart';

import '../config/api_config.dart';
import '../services/neuroflow_api.dart';
import '../state/simulator_settings.dart';
import '../theme/app_colors.dart';
import '../theme/app_text.dart';
import '../widgets/status_bar_painter.dart';

/// Tune synthetic EEG and setup speed while testing without hardware.
class SimulatorPanelScreen extends StatefulWidget {
  const SimulatorPanelScreen({super.key});

  @override
  State<SimulatorPanelScreen> createState() => _SimulatorPanelScreenState();
}

class _SimulatorPanelScreenState extends State<SimulatorPanelScreen> {
  String? _ping;

  Future<void> _checkApi() async {
    setState(() => _ping = '…');
    try {
      final h = await NeuroflowApi.health();
      setState(() => _ping = 'OK ${ApiConfig.baseUrl} → $h');
    } catch (e) {
      setState(() => _ping = 'API error: $e');
    }
  }

  @override
  Widget build(BuildContext context) {
    final s = SimulatorSettings.instance;
    return Scaffold(
      backgroundColor: AppColors.background,
      body: SafeArea(
        child: ListView(
          padding: const EdgeInsets.all(24),
          children: [
            const FakeStatusBar(),
            Row(
              children: [
                IconButton(
                  onPressed: () => Navigator.pop(context),
                  icon: const Icon(Icons.arrow_back_rounded, color: AppColors.white),
                ),
                Expanded(child: Text('Simulator & API', style: AppText.sectionTitle())),
              ],
            ),
            const SizedBox(height: 8),
            Text(
              'Synthetic EEG only — no headset. Run app with:\n'
              '--dart-define=NEUROFLOW_API=http://10.0.2.2:8000 (emulator)',
              style: AppText.cardSubtitle(),
            ),
            const SizedBox(height: 16),
            Text('Base URL: ${ApiConfig.baseUrl}', style: AppText.cardTitle()),
            const SizedBox(height: 8),
            OutlinedButton(
              onPressed: _checkApi,
              child: const Text('Ping (create user probe)'),
            ),
            if (_ping != null) Padding(
              padding: const EdgeInsets.only(top: 8),
              child: Text(_ping!, style: AppText.cardSubtitle()),
            ),
            const SizedBox(height: 24),
            Text('Presets', style: AppText.cardTitle()),
            const SizedBox(height: 8),
            Wrap(
              spacing: 8,
              runSpacing: 8,
              children: [
                FilledButton(
                  onPressed: () {
                    s.applyPresetStressed();
                    setState(() {});
                  },
                  child: const Text('Stressed lean'),
                ),
                FilledButton(
                  onPressed: () {
                    s.applyPresetCalm();
                    setState(() {});
                  },
                  child: const Text('Calm lean'),
                ),
                FilledButton(
                  onPressed: () {
                    s.applyPresetDeep();
                    setState(() {});
                  },
                  child: const Text('Deep lean'),
                ),
              ],
            ),
            const SizedBox(height: 24),
            Text('Live brain: drift per tick (${s.liveBrainDriftPerTick.toStringAsFixed(2)})', style: AppText.cardTitle()),
            Slider(
              value: s.liveBrainDriftPerTick,
              min: 0.02,
              max: 0.2,
              divisions: 18,
              onChanged: (v) {
                s.setLiveBrainDriftPerTick(v);
                setState(() {});
              },
            ),
            Text('Meditation poll: calm drift (${s.meditationPollCalmDrift.toStringAsFixed(2)})', style: AppText.cardTitle()),
            Slider(
              value: s.meditationPollCalmDrift,
              min: 0.0,
              max: 1.0,
              divisions: 20,
              onChanged: (v) {
                s.setMeditationPollCalmDrift(v);
                setState(() {});
              },
            ),
            Text('Meditation setup: ms per step (${s.setupStepDurationMs})', style: AppText.cardTitle()),
            Slider(
              value: s.setupStepDurationMs.toDouble(),
              min: 500,
              max: 4000,
              divisions: 7,
              onChanged: (v) {
                s.setSetupStepDurationMs(v.round());
                setState(() {});
              },
            ),
          ],
        ),
      ),
    );
  }
}
