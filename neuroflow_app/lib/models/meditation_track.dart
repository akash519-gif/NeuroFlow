import 'package:flutter/foundation.dart';

@immutable
class MeditationTrack {
  const MeditationTrack({
    required this.id,
    required this.title,
    required this.subtitle,
    required this.heroImageUrl,
    required this.heroImageAsset,
    required this.badgeImageUrl,
    required this.badgeImageAsset,
    this.audioAssetPath,
  });

  final String id;
  final String title;
  final String subtitle;
  final String heroImageUrl;
  final String heroImageAsset;
  final String badgeImageUrl;
  final String badgeImageAsset;

  /// Bundled asset path (e.g. `assets/audio/om_chanting.mpeg`) when the session should play audio.
  final String? audioAssetPath;
}
