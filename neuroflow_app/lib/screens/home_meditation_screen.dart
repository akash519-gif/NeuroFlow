import 'package:flutter/material.dart';

import '../data/tracks.dart';
import '../figma_assets.dart';
import '../models/meditation_track.dart';
import '../theme/app_colors.dart';
import '../theme/app_text.dart';
import '../widgets/figma_layer_image.dart';
import '../widgets/status_bar_painter.dart';
import 'meditation_setup_screen.dart';
import 'simulator_panel_screen.dart';

/// Figma: Meditation home + duration sheet (node 39:2801).
class HomeMeditationScreen extends StatefulWidget {
  const HomeMeditationScreen({
    super.key,
    this.onBackToWelcome,
    this.autoOpenOmDurationAfterPreview = false,
  });

  /// When set (e.g. opened from Preview), shows back to return to the welcome / Connect Device screen.
  final VoidCallback? onBackToWelcome;

  /// After **Preview**, opens Om duration sheet once so Om audio can be tried without hunting the card.
  final bool autoOpenOmDurationAfterPreview;

  @override
  State<HomeMeditationScreen> createState() => _HomeMeditationScreenState();
}

class _HomeMeditationScreenState extends State<HomeMeditationScreen> {
  @override
  void initState() {
    super.initState();
    if (widget.autoOpenOmDurationAfterPreview) {
      WidgetsBinding.instance.addPostFrameCallback((_) {
        if (!mounted) return;
        final om = MeditationTracks.all.firstWhere((t) => t.id == 'om');
        _openDurationSheet(context, om);
      });
    }
  }

  Future<void> _openDurationSheet(BuildContext context, MeditationTrack track) {
    return showModalBottomSheet<void>(
      context: context,
      isScrollControlled: true,
      backgroundColor: Colors.transparent,
      builder: (ctx) {
        return _DurationSheet(
          track: track,
          onStart: (minutes) {
            Navigator.pop(ctx);
            Navigator.of(context).push<void>(
              MaterialPageRoute<void>(
                builder: (_) => MeditationSetupScreen(
                  track: track,
                  durationMinutes: minutes,
                ),
              ),
            );
          },
        );
      },
    );
  }

  @override
  Widget build(BuildContext context) {
    return ColoredBox(
      color: AppColors.background,
      child: SafeArea(
        bottom: false,
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            const FakeStatusBar(),
            Padding(
              padding: const EdgeInsets.fromLTRB(24, 8, 24, 0),
              child: Row(
                children: [
                  if (widget.onBackToWelcome != null)
                    IconButton(
                      onPressed: widget.onBackToWelcome,
                      tooltip: 'Back',
                      padding: EdgeInsets.zero,
                      constraints: const BoxConstraints(minWidth: 40, minHeight: 40),
                      icon: const Icon(Icons.arrow_back_rounded, color: AppColors.white),
                    ),
                  SizedBox(
                    width: 28,
                    height: 28,
                    child: FigmaLayerImage(
                      assetPath: FigmaAssets.navLogoAsset,
                      networkUrl: FigmaAssets.navLogo,
                      fit: BoxFit.contain,
                      errorBuilder: (_, __, ___) =>
                          const Icon(Icons.spa, color: AppColors.primary, size: 24),
                    ),
                  ),
                  const SizedBox(width: 8),
                  Expanded(child: Text('Oum', style: AppText.navTitle())),
                  IconButton(
                    tooltip: 'Simulator & API',
                    padding: EdgeInsets.zero,
                    constraints: const BoxConstraints(minWidth: 40, minHeight: 40),
                    onPressed: () {
                      Navigator.of(context).push<void>(
                        MaterialPageRoute<void>(builder: (_) => const SimulatorPanelScreen()),
                      );
                    },
                    icon: const Icon(Icons.tune_rounded, color: AppColors.white, size: 22),
                  ),
                  Container(
                    padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 6),
                    decoration: BoxDecoration(
                      color: AppColors.tagConnectedBg,
                      borderRadius: BorderRadius.circular(32),
                    ),
                    child: Row(
                      mainAxisSize: MainAxisSize.min,
                      children: [
                        SizedBox(
                          width: 12,
                          height: 12,
                          child: FigmaLayerImage(
                            assetPath: FigmaAssets.connectedSymbolAsset,
                            networkUrl: FigmaAssets.connectedSymbol,
                            errorBuilder: (_, __, ___) => const SizedBox(),
                          ),
                        ),
                        const SizedBox(width: 4),
                        Text('Connected', style: AppText.tagSmall()),
                      ],
                    ),
                  ),
                ],
              ),
            ),
            const SizedBox(height: 16),
            Padding(
              padding: const EdgeInsets.only(left: 25, right: 24),
              child: Text(
                'Select mode of meditation',
                style: AppText.sectionTitle(),
              ),
            ),
            const SizedBox(height: 12),
            Expanded(
              child: ListView.separated(
                padding: const EdgeInsets.fromLTRB(24, 0, 24, 24),
                itemCount: MeditationTracks.all.length,
                separatorBuilder: (_, __) => const SizedBox(height: 11),
                itemBuilder: (context, i) {
                  final track = MeditationTracks.all[i];
                  return _MeditationCard(
                    track: track,
                    onTap: () => _openDurationSheet(context, track),
                  );
                },
              ),
            ),
          ],
        ),
      ),
    );
  }
}

class _MeditationCard extends StatelessWidget {
  const _MeditationCard({required this.track, required this.onTap});

  final MeditationTrack track;
  final VoidCallback onTap;

  @override
  Widget build(BuildContext context) {
    return Material(
      color: Colors.transparent,
      child: InkWell(
        onTap: onTap,
        borderRadius: BorderRadius.circular(16),
        child: Container(
          padding: const EdgeInsets.all(16),
          decoration: BoxDecoration(
            borderRadius: BorderRadius.circular(16),
            border: Border.all(color: AppColors.cardBorder, width: 0.5),
          ),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              ClipRRect(
                borderRadius: BorderRadius.circular(12),
                child: SizedBox(
                  height: 138,
                  width: double.infinity,
                  child: Stack(
                    fit: StackFit.expand,
                    children: [
                      FigmaLayerImage(
                        assetPath: track.heroImageAsset,
                        networkUrl: track.heroImageUrl,
                        fit: BoxFit.cover,
                        errorBuilder: (_, __, ___) => Container(
                          color: AppColors.sheetBackground,
                          child: const Icon(Icons.landscape_outlined,
                              color: AppColors.tagline, size: 48),
                        ),
                      ),
                      Positioned(
                        left: 10,
                        top: 4,
                        child: SizedBox(
                          width: 55,
                          height: 55,
                          child: FigmaLayerImage(
                            assetPath: track.badgeImageAsset,
                            networkUrl: track.badgeImageUrl,
                            fit: BoxFit.contain,
                            errorBuilder: (_, __, ___) => const SizedBox(),
                          ),
                        ),
                      ),
                    ],
                  ),
                ),
              ),
              const SizedBox(height: 10),
              Row(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Expanded(
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(track.title, style: AppText.cardTitle()),
                        const SizedBox(height: 4),
                        Text(track.subtitle, style: AppText.cardSubtitle()),
                      ],
                    ),
                  ),
                  const SizedBox(width: 7),
                  SizedBox(
                    width: 24,
                    height: 24,
                    child: FigmaLayerImage(
                      assetPath: FigmaAssets.arrowRightAsset,
                      networkUrl: FigmaAssets.arrowRight,
                      errorBuilder: (_, __, ___) => Icon(
                        Icons.chevron_right,
                        color: AppColors.white.withValues(alpha: 0.7),
                      ),
                    ),
                  ),
                ],
              ),
            ],
          ),
        ),
      ),
    );
  }
}

class _DurationSheet extends StatefulWidget {
  const _DurationSheet({required this.track, required this.onStart});

  final MeditationTrack track;
  final void Function(int minutes) onStart;

  @override
  State<_DurationSheet> createState() => _DurationSheetState();
}

class _DurationSheetState extends State<_DurationSheet> {
  int _selected = 5;
  static const _options = [3, 5, 10];

  @override
  Widget build(BuildContext context) {
    return Container(
      decoration: const BoxDecoration(
        color: AppColors.sheetBackground,
        borderRadius: BorderRadius.vertical(top: Radius.circular(32)),
        border: Border(top: BorderSide(color: AppColors.white)),
      ),
      child: Padding(
        padding: EdgeInsets.only(
          bottom: MediaQuery.paddingOf(context).bottom + 16,
        ),
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            const SizedBox(height: 23),
            Text('Select Duration', style: AppText.sheetTitle()),
            const SizedBox(height: 11),
            for (var i = 0; i < _options.length; i++) ...[
              if (i > 0)
                Divider(
                  height: 1,
                  thickness: 1,
                  color: AppColors.white.withValues(alpha: 0.08),
                ),
              _DurationRow(
                minutes: _options[i],
                selected: _selected == _options[i],
                onTap: () => setState(() => _selected = _options[i]),
              ),
            ],
            const SizedBox(height: 16),
            SizedBox(
              width: double.infinity,
              child: FilledButton(
                style: FilledButton.styleFrom(
                  backgroundColor: AppColors.primary,
                  foregroundColor: AppColors.white,
                  padding: const EdgeInsets.symmetric(vertical: 16),
                  shape: const RoundedRectangleBorder(),
                ),
                onPressed: () => widget.onStart(_selected),
                child: Row(
                  mainAxisAlignment: MainAxisAlignment.center,
                  children: [
                    Text(
                      'Start Meditation',
                      style: AppText.buttonLabel(color: AppColors.white),
                    ),
                    const SizedBox(width: 12),
                    const Icon(Icons.arrow_forward, size: 22, color: AppColors.white),
                  ],
                ),
              ),
            ),
          ],
        ),
      ),
    );
  }
}

class _DurationRow extends StatelessWidget {
  const _DurationRow({
    required this.minutes,
    required this.selected,
    required this.onTap,
  });

  final int minutes;
  final bool selected;
  final VoidCallback onTap;

  @override
  Widget build(BuildContext context) {
    return InkWell(
      onTap: onTap,
      child: Padding(
        padding: const EdgeInsets.symmetric(horizontal: 24, vertical: 11),
        child: Row(
          children: [
            RichText(
              text: TextSpan(
                style: AppText.durationNumber(),
                children: [
                  TextSpan(text: '$minutes '),
                  TextSpan(text: 'minutes', style: AppText.durationUnit()),
                ],
              ),
            ),
            const Spacer(),
            Icon(
              selected ? Icons.radio_button_checked : Icons.radio_button_off,
              color: selected ? AppColors.primary : AppColors.durationMuted,
              size: 24,
            ),
          ],
        ),
      ),
    );
  }
}
