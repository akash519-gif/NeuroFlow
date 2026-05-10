import 'dart:async';

import 'package:flutter/material.dart';

import '../services/neuroflow_api.dart';
import '../theme/app_colors.dart';
import '../theme/app_text.dart';
import 'main_shell_screen.dart';

/// Post-session stats; loads `/sessions/{id}/report` when [sessionId] is set.
class SessionSummaryScreen extends StatefulWidget {
  const SessionSummaryScreen({
    super.key,
    required this.trackTitle,
    required this.durationSeconds,
    this.sessionId,
  });

  final String trackTitle;
  final int durationSeconds;
  final String? sessionId;

  @override
  State<SessionSummaryScreen> createState() => _SessionSummaryScreenState();
}

class _SessionSummaryScreenState extends State<SessionSummaryScreen> {
  Map<String, dynamic>? _report;
  String? _reportErr;
  bool _loading = false;

  @override
  void initState() {
    super.initState();
    final sid = widget.sessionId;
    if (sid != null) {
      _loading = true;
      unawaited(_fetch(sid));
    }
  }

  Future<void> _fetch(String sid) async {
    try {
      final r = await NeuroflowApi.getReport(sid);
      if (!mounted) return;
      setState(() {
        _report = r;
        _loading = false;
        _reportErr = null;
      });
    } catch (e) {
      if (!mounted) return;
      setState(() {
        _loading = false;
        _reportErr = '$e';
      });
    }
  }

  @override
  Widget build(BuildContext context) {
    final minutes = widget.durationSeconds ~/ 60;
    final metrics = _report?['metrics'] as Map<String, dynamic>?;
    final brain = (_report?['brain_activity'] as List<dynamic>?) ?? [];
    final prominent = metrics?['prominent_brain_state'] as String?;

    return Scaffold(
      backgroundColor: AppColors.background,
      appBar: AppBar(
        backgroundColor: AppColors.background,
        foregroundColor: AppColors.white,
        title: Text('Session complete', style: AppText.timerHeaderTitle()),
      ),
      body: Padding(
        padding: const EdgeInsets.all(24),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Icon(Icons.spa_rounded, size: 64, color: AppColors.primary.withValues(alpha: 0.8)),
            const SizedBox(height: 24),
            Text('Nice work', style: AppText.sheetTitle()),
            const SizedBox(height: 8),
            Text(widget.trackTitle, style: AppText.cardTitle()),
            const SizedBox(height: 32),
            _row('Total time', '$minutes min'),
            if (_loading) const LinearProgressIndicator(minHeight: 2),
            if (_reportErr != null)
              Text(_reportErr!, style: AppText.cardSubtitle().copyWith(color: Colors.orangeAccent)),
            if (metrics != null) ...[
              if (prominent != null)
                _row('Prominent state', _prettyState(prominent)),
              _row(
                'Stress reduction',
                '${_num(metrics['stress_reduction_percent']).toStringAsFixed(1)}%',
              ),
              _row(
                'Calm time',
                '${_num(metrics['calm_state_duration_seconds']).toInt()} s',
              ),
              _row(
                'Deep meditation',
                '${_num(metrics['deep_meditation_duration_seconds']).toInt()} s',
              ),
              _row(
                'Return to calm',
                metrics['time_to_calm_seconds'] != null
                    ? '${metrics['time_to_calm_seconds']} s'
                    : '—',
              ),
              _row('Mind wandering (est.)', '${metrics['wandering_count'] ?? 0}'),
              _row('Quality score', _num(metrics['overall_quality_score']).toStringAsFixed(1)),
              if (metrics['state_duration_percent'] is Map) ...[
                const SizedBox(height: 8),
                Text('Time in states (%)', style: AppText.cardTitle()),
                const SizedBox(height: 8),
                ...(metrics['state_duration_percent'] as Map<String, dynamic>).entries.map(
                  (e) => _row(_prettyState(e.key), '${e.value}'),
                ),
              ],
            ] else if (!_loading && widget.sessionId != null)
              Text('No metrics payload', style: AppText.cardSubtitle()),
            if (brain.isNotEmpty) ...[
              const SizedBox(height: 16),
              Text('Brain activity (alpha %)', style: AppText.cardTitle()),
              const SizedBox(height: 8),
              SizedBox(
                height: 100,
                child: CustomPaint(
                  painter: _SparklinePainter(
                    brain.map((e) => _num((e as Map)['alpha'])).toList(),
                  ),
                  child: const SizedBox.expand(),
                ),
              ),
            ],
            const Spacer(),
            FilledButton(
              style: FilledButton.styleFrom(
                backgroundColor: AppColors.primary,
                minimumSize: const Size.fromHeight(52),
              ),
              onPressed: () {
                Navigator.of(context).pushAndRemoveUntil<void>(
                  MaterialPageRoute<void>(builder: (_) => const MainShellScreen()),
                  (route) => false,
                );
              },
              child: Text('Back to home', style: AppText.buttonLabel(color: AppColors.onPrimary)),
            ),
          ],
        ),
      ),
    );
  }

  Widget _row(String k, String v) {
    return Padding(
      padding: const EdgeInsets.only(bottom: 16),
      child: Row(
        mainAxisAlignment: MainAxisAlignment.spaceBetween,
        children: [
          Expanded(child: Text(k, style: AppText.cardSubtitle())),
          Text(v, style: AppText.cardTitle()),
        ],
      ),
    );
  }

  static double _num(dynamic v) {
    if (v == null) return 0;
    if (v is num) return v.toDouble();
    return double.tryParse('$v') ?? 0;
  }

  static String _prettyState(String raw) {
    switch (raw) {
      case 'deep_meditation':
        return 'Deep meditation';
      case 'stressed':
        return 'Stressed';
      case 'active':
        return 'Active';
      case 'calm':
        return 'Relaxed calm';
      default:
        return raw;
    }
  }
}

class _SparklinePainter extends CustomPainter {
  _SparklinePainter(this.values);

  final List<double> values;

  @override
  void paint(Canvas canvas, Size size) {
    if (values.length < 2) return;
    final paint = Paint()
      ..color = AppColors.primary
      ..strokeWidth = 2
      ..style = PaintingStyle.stroke;
    final minV = values.reduce((a, b) => a < b ? a : b);
    final maxV = values.reduce((a, b) => a > b ? a : b);
    final range = (maxV - minV).abs() < 1e-6 ? 1.0 : (maxV - minV);
    final path = Path();
    for (var i = 0; i < values.length; i++) {
      final x = i / (values.length - 1) * size.width;
      final y = size.height - ((values[i] - minV) / range) * (size.height * 0.85) - size.height * 0.05;
      if (i == 0) {
        path.moveTo(x, y);
      } else {
        path.lineTo(x, y);
      }
    }
    canvas.drawPath(path, paint);
  }

  @override
  bool shouldRepaint(covariant _SparklinePainter oldDelegate) =>
      oldDelegate.values != values;
}
