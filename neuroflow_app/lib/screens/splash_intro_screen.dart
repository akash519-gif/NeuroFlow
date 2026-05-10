import 'package:flutter/material.dart';

import '../figma_assets.dart';
import '../theme/app_colors.dart';
import '../theme/app_text.dart';
import '../widgets/figma_layer_image.dart';
import '../widgets/status_bar_painter.dart';
import 'splash_welcome_screen.dart';

/// Figma: "Splash 3" (node 43:5331) — logo + title, no CTA.
class SplashIntroScreen extends StatefulWidget {
  const SplashIntroScreen({super.key});

  @override
  State<SplashIntroScreen> createState() => _SplashIntroScreenState();
}

class _SplashIntroScreenState extends State<SplashIntroScreen> {
  @override
  void initState() {
    super.initState();
    Future<void>.delayed(const Duration(seconds: 2), () {
      if (!mounted) return;
      Navigator.of(context).pushReplacement(
        MaterialPageRoute<void>(
          builder: (_) => const SplashWelcomeScreen(),
        ),
      );
    });
  }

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
                Expanded(
                  child: _brandBlock(
                    FigmaAssets.splashLogoAsset,
                    FigmaAssets.splashLogo,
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

  Widget _brandBlock(String logoAsset, String logoUrl) {
    return Column(
      mainAxisAlignment: MainAxisAlignment.center,
      children: [
        SizedBox(
          width: 119,
          height: 142,
          child: FigmaLayerImage(
            assetPath: logoAsset,
            networkUrl: logoUrl,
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
