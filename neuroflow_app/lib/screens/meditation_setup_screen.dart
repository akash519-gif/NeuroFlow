import 'dart:async';
import 'dart:math' as math;

import 'package:flutter/material.dart';

import '../models/meditation_track.dart';
import '../state/simulator_settings.dart';
import '../figma_assets.dart';
import '../theme/app_colors.dart';
import '../theme/app_text.dart';
import '../widgets/figma_layer_image.dart';
import '../widgets/status_bar_painter.dart';
import 'meditation_timer_screen.dart';

/// Pre-meditation sequence (Figma "Meditation Set up"): band + brain read + start.
class MeditationSetupScreen extends StatefulWidget {
  const MeditationSetupScreen({
    super.key,
    required this.track,
    required this.durationMinutes,
  });

  final MeditationTrack track;
  final int durationMinutes;

  @override
  State<MeditationSetupScreen> createState() => _MeditationSetupScreenState();
}

class _MeditationSetupScreenState extends State<MeditationSetupScreen> {
  int _step = 0;
  bool _running = true;

  @override
  void initState() {
    super.initState();
    unawaited(_runSequence());
  }

  Future<void> _runSequence() async {
    final ms = SimulatorSettings.instance.setupStepDurationMs;
    for (var i = 0; i < 6; i++) {
      if (!mounted || !_running) return;
      setState(() => _step = i);
      await Future<void>.delayed(Duration(milliseconds: ms));
    }
    if (!mounted || !_running) return;
    Navigator.of(context).pushReplacement(
      MaterialPageRoute<void>(
        builder: (_) => MeditationTimerScreen(
          track: widget.track,
          durationMinutes: widget.durationMinutes,
        ),
      ),
    );
  }

  String get _title {
    switch (_step) {
      case 0:
        return 'Setting up Oum band';
      case 1:
      case 2:
      case 3:
      case 4:
        return 'Reading Brain Waves';
      case 5:
        return 'Starting Meditation';
      default:
        return '';
    }
  }

  String? get _subtitle {
    switch (_step) {
      case 1:
        return 'Oum is Calibrating with your EEG.';
      case 3:
        return 'Analysing your mind,';
      default:
        return null;
    }
  }

  @override
  Widget build(BuildContext context) {
    return PopScope(
      canPop: true,
      child: Scaffold(
        backgroundColor: AppColors.timerBackground,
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
                      onPressed: () {
                        _running = false;
                        Navigator.of(context).pop();
                      },
                      icon: const Icon(Icons.close, color: AppColors.white),
                    ),
                    Expanded(
                      child: Text(
                        widget.track.title,
                        style: AppText.timerHeaderTitle(),
                        textAlign: TextAlign.center,
                      ),
                    ),
                    const SizedBox(width: 48),
                  ],
                ),
              ),
              const SizedBox(height: 32),
              Center(
                child: SizedBox(
                  width: 120,
                  height: 120,
                  child: CustomPaint(
                    painter: _SineOrbPainter(),
                  ),
                ),
              ),
              const SizedBox(height: 40),
              Padding(
                padding: const EdgeInsets.symmetric(horizontal: 32),
                child: Column(
                  children: [
                    Text(
                      _title,
                      style: AppText.stateLabel(),
                      textAlign: TextAlign.center,
                    ),
                    if (_subtitle != null) ...[
                      const SizedBox(height: 16),
                      Row(
                        mainAxisAlignment: MainAxisAlignment.center,
                        children: [
                          Icon(Icons.spa, color: AppColors.primary.withValues(alpha: 0.9), size: 22),
                          const SizedBox(width: 8),
                          Flexible(
                            child: Text(
                              _subtitle!,
                              style: AppText.captionWhite(),
                              textAlign: TextAlign.center,
                            ),
                          ),
                        ],
                      ),
                    ],
                  ],
                ),
              ),
              const Spacer(),
              Padding(
                padding: const EdgeInsets.only(bottom: 48),
                child: Center(
                  child: SizedBox(
                    width: 200,
                    height: 200,
                    child: FigmaLayerImage(
                      assetPath: FigmaAssets.meditationLotusGlowAsset,
                      networkUrl: FigmaAssets.meditationLotusGlow,
                      fit: BoxFit.contain,
                      errorBuilder: (_, __, ___) => Icon(
                        Icons.local_florist_rounded,
                        size: 140,
                        color: AppColors.white.withValues(alpha: 0.35),
                      ),
                    ),
                  ),
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }
}

class _SineOrbPainter extends CustomPainter {
  @override
  void paint(Canvas canvas, Size size) {
    final c = Offset(size.width / 2, size.height / 2);
    final r = size.shortestSide / 2;
    canvas.drawCircle(
      c,
      r,
      Paint()
        ..color = AppColors.white.withValues(alpha: 0.12)
        ..style = PaintingStyle.fill,
    );
    final path = Path();
    const samples = 48;
    for (var i = 0; i <= samples; i++) {
      final t = i / samples;
      final x = t * size.width;
      final y = c.dy + math.sin(t * math.pi * 4) * (r * 0.35);
      if (i == 0) {
        path.moveTo(x, y);
      } else {
        path.lineTo(x, y);
      }
    }
    canvas.drawPath(
      path,
      Paint()
        ..color = AppColors.white.withValues(alpha: 0.85)
        ..style = PaintingStyle.stroke
        ..strokeWidth = 2,
    );
  }

  @override
  bool shouldRepaint(covariant CustomPainter oldDelegate) => false;
}
