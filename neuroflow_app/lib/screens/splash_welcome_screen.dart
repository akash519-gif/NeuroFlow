import 'package:flutter/material.dart';

import '../figma_assets.dart';
import '../theme/app_colors.dart';
import '../theme/app_text.dart';
import '../widgets/figma_layer_image.dart';
import '../widgets/status_bar_painter.dart';
import 'live_brain_activity_screen.dart';
import 'main_shell_screen.dart';

/// Figma: "Splash 4" (node 43:5370) — CTA + Preview.
class SplashWelcomeScreen extends StatelessWidget {
  const SplashWelcomeScreen({super.key});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: AppColors.background,
      body: Stack(
        children: [
          _decorativeGlow(),
          SafeArea(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                const FakeStatusBar(),
                Align(
                  alignment: Alignment.centerRight,
                  child: Padding(
                    padding: const EdgeInsets.only(right: 24, top: 8),
                    child: TextButton.icon(
                      onPressed: () {
                        // Use push (not pushReplacement) so system back returns here
                        // for "Connect Device" / Preview.
                        Navigator.of(context).push<void>(
                          MaterialPageRoute<void>(
                            builder: (_) => const MainShellScreen(fromPreview: true),
                          ),
                        );
                      },
                      icon: FigmaLayerImage(
                        assetPath: FigmaAssets.iconPlayAsset,
                        networkUrl: FigmaAssets.iconPlay,
                        width: 16,
                        height: 16,
                        errorBuilder: (_, __, ___) => const Icon(
                          Icons.play_arrow_rounded,
                          color: AppColors.white,
                          size: 20,
                        ),
                      ),
                      label: Text('Preview', style: AppText.previewLabel()),
                    ),
                  ),
                ),
                Expanded(
                  child: _brandBlock(),
                ),
                Padding(
                  padding: const EdgeInsets.fromLTRB(19, 0, 19, 36),
                  child: SizedBox(
                    width: double.infinity,
                    height: 56,
                    child: FilledButton(
                      style: FilledButton.styleFrom(
                        backgroundColor: AppColors.primary,
                        foregroundColor: AppColors.onPrimary,
                        shape: const StadiumBorder(),
                        elevation: 0,
                      ),
                      onPressed: () {
                        Navigator.of(context).push<void>(
                          MaterialPageRoute<void>(
                            builder: (_) => const LiveBrainActivityScreen(),
                          ),
                        );
                      },
                      child: Text('Connect Device', style: AppText.buttonLabel()),
                    ),
                  ),
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }

  Widget _decorativeGlow() {
    return IgnorePointer(
      child: Container(
        decoration: BoxDecoration(
          gradient: RadialGradient(
            center: const Alignment(0, 0.85),
            radius: 1.2,
            colors: [
              AppColors.primary.withValues(alpha: 0.06),
              Colors.transparent,
            ],
          ),
        ),
      ),
    );
  }

  Widget _brandBlock() {
    return Column(
      mainAxisAlignment: MainAxisAlignment.center,
      children: [
        SizedBox(
          width: 119,
          height: 142,
          child: FigmaLayerImage(
            assetPath: FigmaAssets.splash4LogoAsset,
            networkUrl: FigmaAssets.splash4Logo,
            fit: BoxFit.contain,
            errorBuilder: (_, __, ___) => const Icon(
              Icons.spa_rounded,
              size: 96,
              color: AppColors.primary,
            ),
          ),
        ),
        const SizedBox(height: 12),
        Text('Oum', style: AppText.titleOum(), textAlign: TextAlign.center),
        Padding(
          padding: const EdgeInsets.symmetric(horizontal: 32),
          child: Text(
            'Spiritual Meditation , Measured',
            style: AppText.tagline(),
            textAlign: TextAlign.center,
          ),
        ),
      ],
    );
  }
}
