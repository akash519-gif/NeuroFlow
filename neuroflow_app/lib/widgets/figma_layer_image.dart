import 'package:flutter/material.dart';

/// Prefer a bundled PNG (works offline / avoids emulator decode issues with Figma URLs),
/// then fall back to the MCP/network URL when the asset is missing.
class FigmaLayerImage extends StatelessWidget {
  const FigmaLayerImage({
    super.key,
    required this.assetPath,
    required this.networkUrl,
    this.fit,
    this.width,
    this.height,
    this.alignment = Alignment.center,
    this.filterQuality,
    this.errorBuilder,
  });

  final String assetPath;
  final String networkUrl;
  final BoxFit? fit;
  final double? width;
  final double? height;
  final Alignment alignment;
  final FilterQuality? filterQuality;
  final ImageErrorWidgetBuilder? errorBuilder;

  @override
  Widget build(BuildContext context) {
    final fq = filterQuality ?? FilterQuality.low;
    Widget network() => Image.network(
          networkUrl,
          fit: fit,
          width: width,
          height: height,
          alignment: alignment,
          filterQuality: fq,
          errorBuilder: errorBuilder,
        );
    return Image.asset(
      assetPath,
      fit: fit,
      width: width,
      height: height,
      alignment: alignment,
      filterQuality: fq,
      errorBuilder: (_, __, ___) => network(),
    );
  }
}
