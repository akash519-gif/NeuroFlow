import 'dart:async';

import 'package:flutter/material.dart';
import 'package:just_audio/just_audio.dart';

import '../figma_assets.dart';
import '../models/brain_analysis.dart';
import '../models/meditation_track.dart';
import '../services/eeg_demo_signal.dart';
import '../services/neuroflow_api.dart';
import '../state/neuroflow_session.dart';
import '../state/simulator_settings.dart';
import '../theme/app_colors.dart';
import '../theme/app_text.dart';
import '../widgets/figma_layer_image.dart';
import '../widgets/status_bar_painter.dart';
import 'session_summary_screen.dart';

/// Figma: timer / state (node 41:4911 — Stressed variant layout).
class MeditationTimerScreen extends StatefulWidget {
  const MeditationTimerScreen({
    super.key,
    required this.track,
    required this.durationMinutes,
  });

  final MeditationTrack track;
  final int durationMinutes;

  @override
  State<MeditationTimerScreen> createState() => _MeditationTimerScreenState();
}

class _MeditationTimerScreenState extends State<MeditationTimerScreen> {
  late int _remainingSec;
  Timer? _t;
  Timer? _apiTimer;
  AudioPlayer? _audio;
  BrainAnalysis? _neuro;

  @override
  void initState() {
    super.initState();
    _remainingSec = widget.durationMinutes * 60;
    unawaited(_prepareSessionAudio());
    _t = Timer.periodic(const Duration(seconds: 1), (_) {
      if (!mounted) return;
      if (_remainingSec <= 1) {
        _t?.cancel();
        unawaited(_finishSession());
        return;
      }
      setState(() => _remainingSec--);
    });
    if (NeuroflowSession.sessionId != null) {
      _apiTimer = Timer.periodic(const Duration(seconds: 10), (_) => _pollNeuroflow());
      unawaited(_pollNeuroflow());
    }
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

  Future<void> _pollNeuroflow() async {
    final sid = NeuroflowSession.sessionId;
    if (sid == null) return;
    try {
      final chunk = synthesizeEegChunk(calmDrift: SimulatorSettings.instance.meditationPollCalmDrift);
      final a = await NeuroflowApi.analyzeEeg(sid, chunk);
      if (!mounted) return;
      setState(() => _neuro = a);
      final player = _audio;
      if (player != null) {
        await player.setVolume(a.recommendedAudioVolume / 100.0);
      }
    } catch (_) {}
  }

  Future<void> _prepareSessionAudio() async {
    final path = widget.track.audioAssetPath;
    if (path == null || !mounted) return;
    final player = AudioPlayer();
    // Assign before async work so close/dispose always stops playback (no orphan player).
    _audio = player;
    try {
      await player.setAsset(path);
      await player.setLoopMode(LoopMode.one);
      if (!mounted) {
        await _stopSessionAudio();
        return;
      }
      await player.play();
      if (mounted) setState(() {});
    } catch (_) {
      await _stopSessionAudio();
    }
  }

  /// Stops and releases audio. Safe to call multiple times.
  Future<void> _stopSessionAudio() async {
    final audio = _audio;
    _audio = null;
    if (audio == null) return;
    try {
      await audio.stop();
    } catch (_) {}
    try {
      await audio.dispose();
    } catch (_) {}
  }

  Future<void> _finishSession() async {
    final total = widget.durationMinutes * 60;
    await _stopSessionAudio();
    if (!mounted) return;
    final sid = NeuroflowSession.sessionId;
    if (sid != null) {
      try {
        await NeuroflowApi.endSession(sid);
      } catch (_) {}
      NeuroflowSession.clear();
    }
    if (!mounted) return;
    Navigator.of(context).pushReplacement(
      MaterialPageRoute<void>(
        builder: (_) => SessionSummaryScreen(
          trackTitle: widget.track.title,
          durationSeconds: total,
          sessionId: sid,
        ),
      ),
    );
  }

  Future<void> _exitEarly() async {
    _t?.cancel();
    _apiTimer?.cancel();
    await _stopSessionAudio();
    final sid = NeuroflowSession.sessionId;
    if (sid != null) {
      try {
        await NeuroflowApi.endSession(sid);
      } catch (_) {}
      NeuroflowSession.clear();
    }
    if (mounted) Navigator.of(context).pop();
  }

  Future<void> _toggleAudio() async {
    final audio = _audio;
    if (audio == null) return;
    if (audio.playing) {
      await audio.pause();
    } else {
      await audio.play();
    }
    if (mounted) setState(() {});
  }

  @override
  void dispose() {
    _t?.cancel();
    _apiTimer?.cancel();
    unawaited(_stopSessionAudio());
    super.dispose();
  }

  String _fmt() {
    final m = _remainingSec ~/ 60;
    final s = _remainingSec % 60;
    return '${m.toString().padLeft(2, '0')}:${s.toString().padLeft(2, '0')}';
  }

  double get _progress {
    final total = widget.durationMinutes * 60;
    return 1 - (_remainingSec / total);
  }

  @override
  Widget build(BuildContext context) {
    return PopScope(
      canPop: false,
      onPopInvokedWithResult: (bool didPop, dynamic result) {
        if (didPop) return;
        unawaited(_exitEarly());
      },
      child: Scaffold(
      backgroundColor: AppColors.timerBackground,
      body: SafeArea(
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            const FakeStatusBar(),
            SizedBox(
              height: 40,
              child: Stack(
                alignment: Alignment.center,
                children: [
                  Align(
                    alignment: Alignment.centerLeft,
                    child: IconButton(
                      onPressed: () => unawaited(_exitEarly()),
                      icon: const Icon(Icons.close, color: AppColors.white),
                    ),
                  ),
                  Text(
                    widget.track.title,
                    style: AppText.timerHeaderTitle(),
                  ),
                  Align(
                    alignment: Alignment.centerRight,
                    child: Padding(
                      padding: const EdgeInsets.only(right: 8),
                      child: DecoratedBox(
                        decoration: BoxDecoration(
                          color: AppColors.white.withValues(alpha: 0.15),
                          borderRadius: BorderRadius.circular(32),
                        ),
                        child: IconButton(
                          onPressed: widget.track.audioAssetPath == null ? null : _toggleAudio,
                          icon: _audio == null
                              ? FigmaLayerImage(
                                  assetPath: FigmaAssets.timerPlayHeaderAsset,
                                  networkUrl: FigmaAssets.timerPlayHeader,
                                  width: 9,
                                  height: 9,
                                  errorBuilder: (_, __, ___) => Icon(
                                    widget.track.audioAssetPath == null
                                        ? Icons.play_arrow
                                        : Icons.hourglass_empty,
                                    color: AppColors.white,
                                    size: 18,
                                  ),
                                )
                              : Icon(
                                  _audio!.playing ? Icons.pause_rounded : Icons.play_arrow_rounded,
                                  color: AppColors.white,
                                  size: 20,
                                ),
                        ),
                      ),
                    ),
                  ),
                ],
              ),
            ),
            const SizedBox(height: 40),
            Center(
              child: SizedBox(
                width: 205,
                height: 205,
                child: Stack(
                  alignment: Alignment.center,
                  children: [
                    FigmaLayerImage(
                      assetPath: FigmaAssets.timerRingOuterAsset,
                      networkUrl: FigmaAssets.timerRingOuter,
                      width: 205,
                      height: 205,
                      fit: BoxFit.contain,
                      errorBuilder: (_, __, ___) => const SizedBox(),
                    ),
                    FigmaLayerImage(
                      assetPath: FigmaAssets.timerRingInnerAsset,
                      networkUrl: FigmaAssets.timerRingInner,
                      width: 205,
                      height: 205,
                      fit: BoxFit.contain,
                      errorBuilder: (_, __, ___) => const SizedBox(),
                    ),
                    SizedBox(
                      width: 180,
                      height: 180,
                      child: CircularProgressIndicator(
                        value: _progress,
                        strokeWidth: 4,
                        backgroundColor: AppColors.white.withValues(alpha: 0.08),
                        color: AppColors.stateDeepMeditation,
                      ),
                    ),
                    Text(_fmt(), style: AppText.timerDigits()),
                  ],
                ),
              ),
            ),
            const Spacer(),
            Padding(
              padding: const EdgeInsets.symmetric(horizontal: 52),
              child: Column(
                children: [
                  Text(
                    _neuro != null ? _stateTitle(_neuro!.emotionState) : 'Meditation',
                    style: AppText.stateLabel(),
                    textAlign: TextAlign.center,
                  ),
                  const SizedBox(height: 6),
                  Row(
                    mainAxisAlignment: MainAxisAlignment.center,
                    children: [
                      SizedBox(
                        width: 28,
                        height: 28,
                        child: FigmaLayerImage(
                          assetPath: FigmaAssets.timerLogoSmallAsset,
                          networkUrl: FigmaAssets.timerLogoSmall,
                          errorBuilder: (_, __, ___) =>
                              const Icon(Icons.spa, color: AppColors.primary, size: 22),
                        ),
                      ),
                      const SizedBox(width: 5),
                      Text(
                        '${widget.track.title} is in Progress',
                        style: AppText.captionWhite(),
                      ),
                    ],
                  ),
                  const SizedBox(height: 12),
                  Row(
                    mainAxisAlignment: MainAxisAlignment.center,
                    children: [
                      _chip('${_neuro?.recommendedAudioVolume ?? 80}% vol'),
                      const SizedBox(width: 11),
                      _chip(
                        '${(_neuro?.recommendedBinauralHz ?? 8.0).toStringAsFixed(0)} Hz',
                      ),
                    ],
                  ),
                ],
              ),
            ),
            const SizedBox(height: 24),
            SizedBox(
              height: 200,
              child: Center(
                child: SizedBox(
                  width: 180,
                  height: 180,
                  child: FigmaLayerImage(
                    assetPath: FigmaAssets.meditationLotusGlowAsset,
                    networkUrl: FigmaAssets.meditationLotusGlow,
                    fit: BoxFit.contain,
                    errorBuilder: (_, __, ___) => Icon(
                      Icons.spa_rounded,
                      size: 120,
                      color: AppColors.primary.withValues(alpha: 0.35),
                    ),
                  ),
                ),
              ),
            ),
            const SizedBox(height: 16),
          ],
        ),
      ),
      ),
    );
  }

  Widget _chip(String label) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 4),
      decoration: BoxDecoration(
        borderRadius: BorderRadius.circular(17),
        border: Border.all(color: AppColors.white.withValues(alpha: 0.15)),
      ),
      child: Text(label, style: AppText.chipText()),
    );
  }
}
