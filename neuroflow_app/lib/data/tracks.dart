import '../figma_assets.dart';
import '../models/meditation_track.dart';

abstract final class MeditationTracks {
  static const List<MeditationTrack> all = [
    MeditationTrack(
      id: 'om',
      title: 'Om Chanting',
      subtitle:
          'Om, the primordial sound believed to echo through all creation.',
      heroImageUrl: FigmaAssets.cardOmChantingHero,
      heroImageAsset: FigmaAssets.cardOmChantingHeroAsset,
      badgeImageUrl: FigmaAssets.cardOmChantingBadge,
      badgeImageAsset: FigmaAssets.cardOmChantingBadgeAsset,
      audioAssetPath: 'assets/audio/om_chanting.mpeg',
    ),
    MeditationTrack(
      id: 'radha',
      title: 'Radha Radha Jaap',
      subtitle:
          'The sacred space through Sri Radha name, sung with love and surrender.',
      heroImageUrl: FigmaAssets.cardRadhaHero,
      heroImageAsset: FigmaAssets.cardRadhaHeroAsset,
      badgeImageUrl: FigmaAssets.cardRadhaBadge,
      badgeImageAsset: FigmaAssets.cardRadhaBadgeAsset,
    ),
    MeditationTrack(
      id: 'ram',
      title: 'Ram Ram Jaap',
      subtitle:
          'Timeless jap of Ram, where each repetition becomes a moment of devotion',
      heroImageUrl: FigmaAssets.cardRamHero,
      heroImageAsset: FigmaAssets.cardRamHeroAsset,
      badgeImageUrl: FigmaAssets.cardRamBadge,
      badgeImageAsset: FigmaAssets.cardRamBadgeAsset,
    ),
  ];
}
