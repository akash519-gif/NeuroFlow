import 'dart:math';

/// Synthetic 10 s @ 256 Hz chunk for API demo (multi-band + noise).
List<double> synthesizeEegChunk({double calmDrift = 0.0}) {
  final rnd = Random();
  const n = 2560;
  const sr = 256.0;
  final out = <double>[];
  final drift = calmDrift.clamp(0.0, 1.0);
  for (var i = 0; i < n; i++) {
    final t = i / sr;
    final delta = 0.08 * sin(2 * pi * 2.0 * t);
    final theta = (0.12 + drift * 0.1) * sin(2 * pi * 6.0 * t);
    final alpha = (0.14 + drift * 0.12) * sin(2 * pi * 10.0 * t);
    final beta = (0.14 - drift * 0.06) * sin(2 * pi * 19.0 * t);
    final gamma = (0.07 - drift * 0.03) * sin(2 * pi * 38.0 * t);
    final noise = (rnd.nextDouble() - 0.5) * 0.025;
    out.add((delta + theta + alpha + beta + gamma + noise) * 50.0);
  }
  return out;
}
