import 'dart:async';

import 'package:flutter/material.dart';

import '../models/brain_analysis.dart';
import '../services/eeg_demo_signal.dart';
import '../services/neuroflow_api.dart';
import '../state/neuroflow_session.dart';
import '../state/simulator_settings.dart';
import '../theme/app_colors.dart';
import '../theme/app_text.dart';
import '../widgets/status_bar_painter.dart';
import 'main_shell_screen.dart';
import 'simulator_panel_screen.dart';

/// Demo live EEG + band power (256 Hz chunks via REST). PRD: live brain activity step.
class LiveBrainActivityScreen extends StatefulWidget {
  const LiveBrainActivityScreen({super.key});

  @override
  State<LiveBrainActivityScreen> createState() => _LiveBrainActivityScreenState();
}

class _LiveBrainActivityScreenState extends State<LiveBrainActivityScreen> {
  BrainAnalysis? _last;
  List<double> _wavePreview = [];
  String? _error;
  bool _starting = true;
  int _tick = 0;
  Timer? _poll;

  @override
  void initState() {
    super.initState();
    unawaited(_bootstrap());
  }

  Future<void> _bootstrap() async {
    try {
      await NeuroflowApi.ensureUser(NeuroflowSession.userId);
      final sid = await NeuroflowApi.startSession(NeuroflowSession.userId);
      NeuroflowSession.sessionId = sid;
      if (!mounted) return;
      setState(() => _starting = false);
      await _runAnalyze();
      _poll = Timer.periodic(const Duration(seconds: 8), (_) => _runAnalyze());
    } catch (e) {
      if (!mounted) return;
      setState(() {
        _starting = false;
        _error = '$e';
      });
    }
  }

  Future<void> _runAnalyze() async {
    final sid = NeuroflowSession.sessionId;
    if (sid == null) return;
    try {
      final drift = (_tick * SimulatorSettings.instance.liveBrainDriftPerTick).clamp(0.0, 1.0);
      _tick++;
      final chunk = synthesizeEegChunk(calmDrift: drift);
      final a = await NeuroflowApi.analyzeEeg(sid, chunk);
      if (!mounted) return;
      setState(() {
        _last = a;
        _wavePreview = chunk.length > 256 ? chunk.sublist(chunk.length - 256) : chunk;
        _error = null;
      });
    } catch (e) {
      if (!mounted) return;
      setState(() => _error = '$e');
    }
  }

  @override
  void dispose() {
    _poll?.cancel();
    super.dispose();
  }

  String _stateTitle(String raw) {
    switch (raw) {
      case 'deep_meditation':
        return 'Deep Meditation';
      case 'stressed':
        return 'Stressed';
      case 'active':
        return 'Active';
      case 'calm':
        return 'Relaxed Calm';
      default:
        return raw;
    }
  }

  @override
  Widget build(BuildContext context) {
    return ListenableBuilder(
      listenable: SimulatorSettings.instance,
      builder: (context, _) {
        return Scaffold(
          backgroundColor: AppColors.background,
          body: SafeArea(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                const FakeStatusBar(),
                Padding(
                  padding: const EdgeInsets.symmetric(horizontal: 8),
                  child: Row(
                    children: [
                      IconButton(
                        onPressed: () => Navigator.of(context).pop(),
                        icon: const Icon(Icons.arrow_back_rounded, color: AppColors.white),
                      ),
                      Expanded(
                        child: Text('Live brain activity', style: AppText.sectionTitle()),
                      ),
                      IconButton(
                        tooltip: 'Simulator & API',
                        onPressed: () {
                          Navigator.of(context).push<void>(
                            MaterialPageRoute<void>(builder: (_) => const SimulatorPanelScreen()),
                          );
                        },
                        icon: const Icon(Icons.tune_rounded, color: AppColors.white),
                      ),
                    ],
                  ),
                ),
            if (_starting) const LinearProgressIndicator(minHeight: 2),
            if (_error != null)
              Padding(
                padding: const EdgeInsets.all(16),
                child: Text(
                  _error!,
                  style: AppText.cardSubtitle().copyWith(color: Colors.orangeAccent),
                ),
              ),
            Expanded(
              child: ListView(
                padding: const EdgeInsets.fromLTRB(24, 8, 24, 24),
                children: [
                  if (_last != null) ...[
                    Text(
                      _stateTitle(_last!.emotionState),
                      style: AppText.sheetTitle(),
                      textAlign: TextAlign.center,
                    ),
                    Text(
                      'M.Ex ${_last!.mExcitationRatio.toStringAsFixed(2)} · '
                      'dominant ${_last!.dominantFrequency.toStringAsFixed(1)} Hz · '
                      'conf ${_last!.emotionConfidence.toStringAsFixed(2)}',
                      style: AppText.cardSubtitle(),
                      textAlign: TextAlign.center,
                    ),
                    const SizedBox(height: 16),
                    SizedBox(
                      height: 120,
                      child: CustomPaint(
                        painter: _WaveformPainter(_wavePreview),
                        child: const SizedBox.expand(),
                      ),
                    ),
                    const SizedBox(height: 24),
                    _bandRow('Delta', _last!.delta, AppColors.white),
                    _bandRow('Theta', _last!.theta, AppColors.stateDeepMeditation),
                    _bandRow('Alpha', _last!.alpha, AppColors.primary),
                    _bandRow('Beta', _last!.beta, Colors.lightBlueAccent),
                    _bandRow('Gamma', _last!.gamma, Colors.purpleAccent),
                  ] else if (!_starting)
                    Text(
                      'Waiting for first analysis…',
                      style: AppText.cardSubtitle(),
                      textAlign: TextAlign.center,
                    ),
                ],
              ),
            ),
            Padding(
              padding: const EdgeInsets.fromLTRB(24, 0, 24, 24),
              child: FilledButton(
                style: FilledButton.styleFrom(
                  backgroundColor: AppColors.primary,
                  minimumSize: const Size.fromHeight(52),
                ),
                onPressed: () {
                  Navigator.of(context).pushAndRemoveUntil<void>(
                    MaterialPageRoute<void>(builder: (_) => const MainShellScreen()),
                    (r) => false,
                  );
                },
                child: Text('Continue to meditation', style: AppText.buttonLabel(color: AppColors.onPrimary)),
              ),
            ),
              ],
            ),
          ),
        );
      },
    );
  }

  Widget _bandRow(String label, double pct, Color color) {
    final v = (pct / 100).clamp(0.0, 1.0);
    return Padding(
      padding: const EdgeInsets.only(bottom: 10),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            mainAxisAlignment: MainAxisAlignment.spaceBetween,
            children: [
              Text(label, style: AppText.cardSubtitle()),
              Text('${pct.toStringAsFixed(1)}%', style: AppText.cardTitle()),
            ],
          ),
          const SizedBox(height: 4),
          ClipRRect(
            borderRadius: BorderRadius.circular(4),
            child: LinearProgressIndicator(
              value: v,
              minHeight: 8,
              backgroundColor: AppColors.white.withValues(alpha: 0.08),
              color: color,
            ),
          ),
        ],
      ),
    );
  }
}

class _WaveformPainter extends CustomPainter {
  _WaveformPainter(this.samples);

  final List<double> samples;

  @override
  void paint(Canvas canvas, Size size) {
    if (samples.length < 2) return;
    final paint = Paint()
      ..color = AppColors.primary.withValues(alpha: 0.85)
      ..strokeWidth = 1.2
      ..style = PaintingStyle.stroke;
    final path = Path();
    final mid = size.height / 2;
    final minV = samples.reduce((a, b) => a < b ? a : b);
    final maxV = samples.reduce((a, b) => a > b ? a : b);
    final range = (maxV - minV).abs() < 1e-6 ? 1.0 : (maxV - minV);
    for (var i = 0; i < samples.length; i++) {
      final x = i / (samples.length - 1) * size.width;
      final y = mid - ((samples[i] - minV) / range - 0.5) * (size.height * 0.85);
      if (i == 0) {
        path.moveTo(x, y);
      } else {
        path.lineTo(x, y);
      }
    }
    canvas.drawPath(path, paint);
  }

  @override
  bool shouldRepaint(covariant _WaveformPainter oldDelegate) =>
      oldDelegate.samples != samples;
}
