import 'package:flutter/material.dart';

import '../theme/app_colors.dart';

/// Lightweight fake status bar (9:41 + signal mock) matching Figma density.
class FakeStatusBar extends StatelessWidget {
  const FakeStatusBar({super.key});

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.fromLTRB(24, 16, 24, 8),
      child: Row(
        mainAxisAlignment: MainAxisAlignment.spaceBetween,
        children: [
          const Text(
            '9:41',
            style: TextStyle(
              color: AppColors.white,
              fontSize: 14,
              fontWeight: FontWeight.w600,
              letterSpacing: -0.2,
            ),
          ),
          Row(
            children: [
              _bars(),
              const SizedBox(width: 8),
              Icon(Icons.wifi, size: 16, color: AppColors.white.withValues(alpha: 0.95)),
              const SizedBox(width: 8),
              Icon(Icons.battery_full, size: 18, color: AppColors.white.withValues(alpha: 0.95)),
            ],
          ),
        ],
      ),
    );
  }

  Widget _bars() {
    return Row(
      crossAxisAlignment: CrossAxisAlignment.end,
      children: [
        _bar(4),
        const SizedBox(width: 2),
        _bar(6),
        const SizedBox(width: 2),
        _bar(8),
        const SizedBox(width: 2),
        _bar(10),
      ],
    );
  }

  Widget _bar(double h) {
    return Container(
      width: 3,
      height: h,
      decoration: BoxDecoration(
        color: AppColors.white,
        borderRadius: BorderRadius.circular(999),
      ),
    );
  }
}
