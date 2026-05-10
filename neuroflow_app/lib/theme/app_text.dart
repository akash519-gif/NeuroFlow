import 'package:flutter/material.dart';
import 'package:google_fonts/google_fonts.dart';

import 'app_colors.dart';

abstract final class AppText {
  static TextStyle titleOum({Color? color}) => GoogleFonts.urbanist(
        fontSize: 30,
        fontWeight: FontWeight.w800,
        height: 38 / 30,
        letterSpacing: -0.3,
        color: color ?? AppColors.primary,
      );

  static TextStyle tagline({Color? color}) => GoogleFonts.urbanist(
        fontSize: 16,
        fontWeight: FontWeight.w400,
        height: 38 / 16,
        letterSpacing: -0.16,
        color: color ?? AppColors.tagline,
      );

  static TextStyle buttonLabel({Color? color}) => GoogleFonts.urbanist(
        fontSize: 18,
        fontWeight: FontWeight.w800,
        letterSpacing: -0.072,
        color: color ?? AppColors.onPrimary,
      );

  static TextStyle previewLabel({Color? color}) => GoogleFonts.urbanist(
        fontSize: 18,
        fontWeight: FontWeight.w800,
        letterSpacing: -0.072,
        color: color ?? AppColors.white,
      );

  static TextStyle navTitle() => GoogleFonts.urbanist(
        fontSize: 24,
        fontWeight: FontWeight.w800,
        height: 38 / 24,
        letterSpacing: -0.24,
        color: AppColors.white,
      );

  static TextStyle sectionTitle() => GoogleFonts.urbanist(
        fontSize: 16,
        fontWeight: FontWeight.w800,
        height: 38 / 16,
        letterSpacing: -0.16,
        color: AppColors.white,
      );

  static TextStyle timerHeaderTitle() => GoogleFonts.urbanist(
        fontSize: 20,
        fontWeight: FontWeight.w800,
        height: 38 / 20,
        letterSpacing: -0.2,
        color: AppColors.white,
      );

  static TextStyle cardTitle() => GoogleFonts.urbanist(
        fontSize: 15,
        fontWeight: FontWeight.w600,
        height: 22 / 15,
        letterSpacing: -0.408,
        color: AppColors.white,
      );

  static TextStyle cardSubtitle() => GoogleFonts.urbanist(
        fontSize: 12,
        fontWeight: FontWeight.w400,
        height: 13 / 12,
        letterSpacing: 0.066,
        color: AppColors.labelSecondary,
      );

  static TextStyle tagSmall() => GoogleFonts.urbanist(
        fontSize: 10,
        fontWeight: FontWeight.w700,
        letterSpacing: -0.02,
        color: AppColors.tagConnectedText,
      );

  static TextStyle sheetTitle() => GoogleFonts.urbanist(
        fontSize: 30,
        fontWeight: FontWeight.w800,
        height: 38 / 30,
        letterSpacing: -0.3,
        color: AppColors.white,
      );

  static TextStyle durationNumber() => GoogleFonts.urbanist(
        fontSize: 32,
        fontWeight: FontWeight.w600,
        height: 22 / 32,
        letterSpacing: -0.408,
        color: AppColors.white,
      );

  static TextStyle durationUnit() => GoogleFonts.urbanist(
        fontSize: 17,
        fontWeight: FontWeight.w600,
        height: 22 / 17,
        letterSpacing: -0.408,
        color: AppColors.durationMuted,
      );

  static TextStyle timerDigits() => GoogleFonts.urbanist(
        fontSize: 44,
        fontWeight: FontWeight.w800,
        height: 52.306 / 44,
        letterSpacing: -0.4405,
        color: AppColors.white,
      );

  static TextStyle stateLabel() => GoogleFonts.urbanist(
        fontSize: 24,
        fontWeight: FontWeight.w800,
        height: 38 / 24,
        letterSpacing: -0.24,
        color: AppColors.stateDeepMeditation,
      );

  static TextStyle captionWhite() => GoogleFonts.urbanist(
        fontSize: 14,
        fontWeight: FontWeight.w400,
        height: 38 / 14,
        letterSpacing: -0.14,
        color: AppColors.white,
      );

  static TextStyle chipText() => GoogleFonts.urbanist(
        fontSize: 12,
        fontWeight: FontWeight.w400,
        height: 20 / 12,
        letterSpacing: -0.24,
        color: AppColors.white,
      );
}
