class BrainAnalysis {
  const BrainAnalysis({
    required this.delta,
    required this.theta,
    required this.alpha,
    required this.beta,
    required this.gamma,
    required this.dominantFrequency,
    required this.mExcitationRatio,
    required this.brainState,
    required this.emotionState,
    required this.emotionConfidence,
    required this.recommendedAudioVolume,
    required this.recommendedBinauralHz,
    required this.recommendedAmbience,
  });

  final double delta;
  final double theta;
  final double alpha;
  final double beta;
  final double gamma;
  final double dominantFrequency;
  final double mExcitationRatio;
  final String brainState;
  final String emotionState;
  final double emotionConfidence;
  final int recommendedAudioVolume;
  final double recommendedBinauralHz;
  final String recommendedAmbience;

  factory BrainAnalysis.fromJson(Map<String, dynamic> j) {
    return BrainAnalysis(
      delta: (j['delta'] as num).toDouble(),
      theta: (j['theta'] as num).toDouble(),
      alpha: (j['alpha'] as num).toDouble(),
      beta: (j['beta'] as num).toDouble(),
      gamma: (j['gamma'] as num).toDouble(),
      dominantFrequency: (j['dominant_frequency'] as num).toDouble(),
      mExcitationRatio: (j['m_excitation_ratio'] as num).toDouble(),
      brainState: j['brain_state'] as String,
      emotionState: j['emotion_state'] as String,
      emotionConfidence: (j['emotion_confidence'] as num).toDouble(),
      recommendedAudioVolume: (j['recommended_audio_volume'] as num).toInt(),
      recommendedBinauralHz: (j['recommended_binaural_hz'] as num).toDouble(),
      recommendedAmbience: j['recommended_ambience'] as String,
    );
  }
}
