import 'package:flutter/foundation.dart';

/// Runtime synthetic EEG + setup timing (adjust from Simulator panel while testing).
class SimulatorSettings extends ChangeNotifier {
  SimulatorSettings._();
  static final SimulatorSettings instance = SimulatorSettings._();

  /// Per poll tick on Live Brain (ramps toward 1.0).
  double liveBrainDriftPerTick = 0.06;

  /// Each `/eeg/analyze` during meditation when session is active.
  double meditationPollCalmDrift = 0.45;

  /// Delay between meditation setup steps (ms). Lower = faster QA.
  int setupStepDurationMs = 2000;

  void setLiveBrainDriftPerTick(double v) {
    liveBrainDriftPerTick = v.clamp(0.01, 0.5);
    notifyListeners();
  }

  void setMeditationPollCalmDrift(double v) {
    meditationPollCalmDrift = v.clamp(0.0, 1.0);
    notifyListeners();
  }

  void setSetupStepDurationMs(int v) {
    setupStepDurationMs = v.clamp(500, 10000);
    notifyListeners();
  }

  void applyPresetStressed() {
    liveBrainDriftPerTick = 0.02;
    meditationPollCalmDrift = 0.1;
    notifyListeners();
  }

  void applyPresetCalm() {
    liveBrainDriftPerTick = 0.08;
    meditationPollCalmDrift = 0.55;
    notifyListeners();
  }

  void applyPresetDeep() {
    liveBrainDriftPerTick = 0.12;
    meditationPollCalmDrift = 0.85;
    notifyListeners();
  }
}
