import 'package:flutter/material.dart';

import '../theme/app_colors.dart';
import 'home_meditation_screen.dart';

/// Placeholder for Figma home / explore / profile until those frames are wired.
class MainShellScreen extends StatefulWidget {
  const MainShellScreen({super.key, this.fromPreview = false});

  /// When true (welcome **Preview**), home auto-opens Om duration so audio can be tested in one flow.
  final bool fromPreview;

  @override
  State<MainShellScreen> createState() => _MainShellScreenState();
}

class _MainShellScreenState extends State<MainShellScreen> {
  int _index = 0;

  @override
  Widget build(BuildContext context) {
    final bodies = <Widget>[
      HomeMeditationScreen(
        onBackToWelcome: () => Navigator.of(context).pop(),
        autoOpenOmDurationAfterPreview: widget.fromPreview,
      ),
      const Center(
        child: Text(
          'Explore',
          style: TextStyle(color: AppColors.white, fontSize: 22),
        ),
      ),
      const Center(
        child: Text(
          'Profile',
          style: TextStyle(color: AppColors.white, fontSize: 22),
        ),
      ),
    ];
    return PopScope(
      canPop: false,
      onPopInvokedWithResult: (bool didPop, dynamic result) {
        if (didPop) return;
        // Predictive back / emulator: pop this shell to return to Connect Device screen.
        Navigator.of(context).maybePop();
      },
      child: Scaffold(
      backgroundColor: AppColors.background,
      body: bodies[_index],
      bottomNavigationBar: NavigationBar(
        backgroundColor: const Color(0xFF1A1A1A),
        indicatorColor: AppColors.primary.withValues(alpha: 0.2),
        selectedIndex: _index,
        onDestinationSelected: (i) => setState(() => _index = i),
        destinations: const [
          NavigationDestination(icon: Icon(Icons.home_outlined), label: 'Home'),
          NavigationDestination(icon: Icon(Icons.explore_outlined), label: 'Explore'),
          NavigationDestination(icon: Icon(Icons.person_outline), label: 'Profile'),
        ],
      ),
      ),
    );
  }
}
