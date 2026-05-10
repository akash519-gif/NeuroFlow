/// Holds active backend session for demo / simulator flows.
class NeuroflowSession {
  NeuroflowSession._();

  static String? sessionId;
  static const String userId = 'flutter_demo';

  static void clear() {
    sessionId = null;
  }
}
