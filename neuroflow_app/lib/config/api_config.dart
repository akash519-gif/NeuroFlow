/// Backend base URL. Android emulator: `http://10.0.2.2:8000`.
/// Override: `flutter run --dart-define=NEUROFLOW_API=http://10.0.2.2:8000`
class ApiConfig {
  ApiConfig._();

  static const String baseUrl = String.fromEnvironment(
    'NEUROFLOW_API',
    defaultValue: 'http://127.0.0.1:8000',
  );
}
