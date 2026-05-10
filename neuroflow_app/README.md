# Neuroflow / Oum (Flutter)

From Figma nodes `43:5331` (Splash 3) and `43:5370` (Splash 4).

1. Install Flutter SDK.
2. `cd neuroflow_app` → `flutter create .` (adds `android/` / `ios/`).
3. `flutter pub get` → `flutter run`.

Bundled PNGs live in `assets/images/` (see `lib/figma_assets.dart`). To replace placeholders with real Figma art, use **`docs/FIGMA_ASSETS_EXPORT.md`** (`FIGMA_ACCESS_TOKEN` + `scripts/figma_export_neuroflow_assets.py`, or manual Export from Figma). MCP asset URLs in `figma_assets.dart` expire and often break on the emulator.
