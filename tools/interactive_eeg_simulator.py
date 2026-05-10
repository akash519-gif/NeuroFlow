#!/usr/bin/env python3
"""
Interactive EEG simulator for NeuroFlow — no hardware required.

  - local: generate synthetic 256 Hz chunks, classify with PRD rules in-process.
  - api: create session and POST /eeg/analyze to a running FastAPI server.

Run from repo root:
  python tools/interactive_eeg_simulator.py local
  python tools/interactive_eeg_simulator.py api --base http://127.0.0.1:8000
"""
from __future__ import annotations

import argparse
import json
import sys
import urllib.error
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

# Repo layout: NeuroFlow/tools/this_file.py, NeuroFlow/backend = package root
REPO_ROOT = Path(__file__).resolve().parent.parent
BACKEND_ROOT = REPO_ROOT / "backend"
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

from signal_processing.eeg_simulator import BrainWaveConfig, EEGSimulator  # noqa: E402
from signal_processing.emotion_classifier import EmotionClassifier, EmotionState  # noqa: E402
from signal_processing.eeg_processor import EEGProcessor  # noqa: E402


PRESETS: Dict[str, BrainWaveConfig] = {
    "1": BrainWaveConfig(0.10, 0.15, 0.20, 0.45, 0.10),  # high beta — often stressed/active
    "2": BrainWaveConfig(0.08, 0.12, 0.14, 0.55, 0.08),  # very high beta, low gamma — active
    "3": BrainWaveConfig(0.08, 0.12, 0.14, 0.40, 0.26),  # high beta+gamma — stressed path
    "4": BrainWaveConfig(0.12, 0.32, 0.38, 0.12, 0.06),  # calm-ish
    "5": BrainWaveConfig(0.22, 0.45, 0.25, 0.05, 0.03),  # deep-ish
    "6": BrainWaveConfig(0.10, 0.15, 0.20, 0.40, 0.15),  # baseline
}


PRESET_LABELS = {
    "1": "High beta (stressy / alert)",
    "2": "Very high beta, lower gamma (often Active)",
    "3": "High beta + gamma (often Stressed if M.Ex < 1)",
    "4": "Alpha/theta weighted (Relaxed Calm tendency)",
    "5": "Theta/delta weighted (Deep Meditation tendency)",
    "6": "Baseline mix",
}


def _http_request(
    method: str,
    url: str,
    payload: Optional[dict] = None,
    timeout: float = 60.0,
) -> Tuple[int, Any]:
    data = None
    headers = {}
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            body = resp.read().decode("utf-8")
            code = resp.status
            if not body:
                return code, None
            return code, json.loads(body)
    except urllib.error.HTTPError as e:
        err_body = e.read().decode("utf-8", errors="replace")
        try:
            parsed = json.loads(err_body) if err_body else None
        except json.JSONDecodeError:
            parsed = err_body
        raise RuntimeError(f"HTTP {e.code}: {parsed}") from e


def _print_analysis_local(sig, classifier: EmotionClassifier) -> None:
    r = classifier.classify_state(sig)
    p = r.brain_waves
    print(
        f"  state={r.state.value}  conf={r.confidence:.3f}  M.Ex={r.m_excitation_ratio:.3f}\n"
        f"  bands %: d={p.delta:.1f} th={p.theta:.1f} a={p.alpha:.1f} "
        f"b={p.beta:.1f} g={p.gamma:.1f}\n"
        f"  audio: vol={r.audio_settings['volume']}  "
        f"bin={r.audio_settings['binaural_hz']} Hz  "
        f"amb={r.audio_settings['ambience']}"
    )


def _print_analysis_api(j: dict) -> None:
    print(
        f"  state={j.get('emotion_state')}  conf={j.get('emotion_confidence'):.3f}  "
        f"M.Ex={j.get('m_excitation_ratio'):.3f}\n"
        f"  bands %: d={j['delta']:.1f} th={j['theta']:.1f} a={j['alpha']:.1f} "
        f"b={j['beta']:.1f} g={j['gamma']:.1f}\n"
        f"  audio: vol={j.get('recommended_audio_volume')}  "
        f"bin={j.get('recommended_binaural_hz')} Hz  "
        f"amb={j.get('recommended_ambience')}"
    )


def run_local_menu() -> None:
    sim = EEGSimulator(sampling_rate=256)
    clf = EmotionClassifier(EEGProcessor(sampling_rate=256))
    print("=== NeuroFlow interactive simulator (LOCAL) ===\n")
    while True:
        print("Presets:")
        for k, label in PRESET_LABELS.items():
            print(f"  [{k}] {label}")
        print("  [c] Custom relative weights (delta theta alpha beta gamma)")
        print("  [q] Quit")
        choice = input("Choice: ").strip().lower()
        if choice == "q":
            break
        if choice == "c":
            try:
                raw = input("Five numbers, space-separated (e.g. 0.1 0.2 0.3 0.25 0.15): ")
                parts = [float(x) for x in raw.split()]
                if len(parts) != 5:
                    print("Need exactly 5 numbers.\n")
                    continue
                cfg = BrainWaveConfig(*parts)
            except ValueError:
                print("Invalid numbers.\n")
                continue
        elif choice in PRESETS:
            cfg = PRESETS[choice]
        else:
            print("Unknown choice.\n")
            continue
        sig = sim.generate_raw_signal(duration_seconds=10, wave_config=cfg)
        print(f"Generated {len(sig)} samples (10 s @ 256 Hz).")
        _print_analysis_local(sig, clf)
        print()


def run_api_menu(base: str) -> None:
    base = base.rstrip("/")
    sim = EEGSimulator(sampling_rate=256)
    user_id = "sim_cli_user"
    print("=== NeuroFlow interactive simulator (API) ===\n")
    print(f"Base URL: {base}\n")
    _http_request("POST", f"{base}/users/create", {"user_id": user_id, "age": 30, "preferences": {}})
    code, start_body = _http_request(
        "POST",
        f"{base}/sessions/start",
        {"user_id": user_id, "meditation_mode": "calm"},
    )
    session_id = start_body["session_id"]
    print(f"Session started: {session_id}\n")

    try:
        while True:
            print("Presets:")
            for k, label in PRESET_LABELS.items():
                print(f"  [{k}] {label}")
            print("  [c] Custom weights")
            print("  [e] End session & exit")
            choice = input("Choice: ").strip().lower()
            if choice == "e":
                _http_request("POST", f"{base}/sessions/{session_id}/end")
                print("Session ended.")
                break
            if choice == "c":
                try:
                    raw = input("Five numbers, space-separated: ")
                    parts = [float(x) for x in raw.split()]
                    if len(parts) != 5:
                        print("Need exactly 5 numbers.\n")
                        continue
                    cfg = BrainWaveConfig(*parts)
                except ValueError:
                    print("Invalid numbers.\n")
                    continue
            elif choice in PRESETS:
                cfg = PRESETS[choice]
            else:
                print("Unknown choice.\n")
                continue
            sig = sim.generate_raw_signal(duration_seconds=10, wave_config=cfg)
            chunk: List[float] = sig.tolist()
            from datetime import datetime

            _, body = _http_request(
                "POST",
                f"{base}/eeg/analyze",
                {
                    "session_id": session_id,
                    "eeg_raw_mV": chunk,
                    "timestamp": datetime.now().isoformat(),
                },
            )
            _print_analysis_api(body)
            print()
    except KeyboardInterrupt:
        print("\nInterrupted — ending session…")
        try:
            _http_request("POST", f"{base}/sessions/{session_id}/end")
        except Exception:
            pass


def run_validate(base: Optional[str]) -> int:
    errors = 0
    sim = EEGSimulator(sampling_rate=256)
    clf = EmotionClassifier(EEGProcessor(sampling_rate=256))

    # Local: expect stressed (high gamma vs beta) for preset 3
    sig = sim.generate_raw_signal(10, PRESETS["3"])
    r = clf.classify_state(sig)
    if r.state not in (EmotionState.STRESSED, EmotionState.ACTIVE):
        print(f"WARN local preset3: expected stressed/active, got {r.state}")
        errors += 1
    else:
        print(f"OK local preset3 -> {r.state.value}")

    sig5 = sim.generate_raw_signal(10, PRESETS["5"])
    r5 = clf.classify_state(sig5)
    if r5.state != EmotionState.DEEP_MEDITATION:
        print(f"WARN local preset5: expected deep_meditation, got {r5.state}")
        errors += 1
    else:
        print("OK local preset5 -> deep_meditation")

    if base:
        base = base.rstrip("/")
        try:
            _, health = _http_request("GET", f"{base}/", timeout=5.0)
            print(f"OK GET / -> {health}")
            user_id = "validate_user"
            _http_request("POST", f"{base}/users/create", {"user_id": user_id, "age": 30, "preferences": {}})
            _, st = _http_request(
                "POST",
                f"{base}/sessions/start",
                {"user_id": user_id, "meditation_mode": "calm"},
            )
            sid = st["session_id"]
            sig = sim.generate_raw_signal(10, PRESETS["4"])
            _, an = _http_request(
                "POST",
                f"{base}/eeg/analyze",
                {
                    "session_id": sid,
                    "eeg_raw_mV": sig.tolist(),
                    "timestamp": __import__("datetime").datetime.now().isoformat(),
                },
            )
            assert "emotion_state" in an and "m_excitation_ratio" in an
            print(f"OK /eeg/analyze -> {an['emotion_state']} M.Ex={an['m_excitation_ratio']:.3f}")
            _http_request("POST", f"{base}/sessions/{sid}/end")
            print("OK session end")
        except Exception as e:
            print(f"FAIL API smoke: {e}")
            errors += 1
    else:
        print("Skip API smoke (no --base).")

    return errors


def main() -> None:
    p = argparse.ArgumentParser(description="NeuroFlow interactive EEG simulator")
    sub = p.add_subparsers(dest="cmd", required=True)

    sub.add_parser("local", help="Classify in-process (no HTTP)")

    ap_api = sub.add_parser("api", help="Drive live FastAPI session")
    ap_api.add_argument("--base", default="http://127.0.0.1:8000", help="API origin")

    ap_val = sub.add_parser("validate", help="Run automated checks")
    ap_val.add_argument("--base", default=None, help="If set, smoke-test HTTP API")

    args = p.parse_args()
    if args.cmd == "local":
        run_local_menu()
    elif args.cmd == "api":
        run_api_menu(args.base)
    elif args.cmd == "validate":
        n = run_validate(args.base)
        sys.exit(1 if n else 0)


if __name__ == "__main__":
    main()
