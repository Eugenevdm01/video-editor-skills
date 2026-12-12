#!/usr/bin/env python3
"""transcribe.py <video> <workdir> [--model medium] [--language en] [--audio-stream 0]

Extracts mono 16 kHz audio (audio16k.wav) and writes word-level timestamps to
transcription_medium.json in the layout prep_cuts.py expects:
  {"segments": [{"start":..,"end":..,"text":"..","words":[{"word":"..","start":..,"end":..,"probability":..}]}]}
The source file is only READ; its audio is never modified.
Requires: ffmpeg, faster-whisper.
"""
import argparse, json, os, subprocess, wave
import numpy as np


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video"); ap.add_argument("workdir")
    ap.add_argument("--model", default="medium", help="tiny/base/small/medium/large-v3")
    ap.add_argument("--language", default="en")
    ap.add_argument("--audio-stream", default="0", help="index among audio streams (0 = first)")
    ap.add_argument("--device", default="cpu")
    ap.add_argument("--compute-type", default="float32", help="float32 is slower but stable; int8 is faster but gave garbled, non-deterministic text on a busy CPU in our tests")
    a = ap.parse_args()
    os.makedirs(a.workdir, exist_ok=True)
    wav = os.path.join(a.workdir, "audio16k.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a.video, "-map", f"0:a:{a.audio_stream}", "-ac", "1",
                    "-ar", "16000", "-c:a", "pcm_s16le", wav], check=True)
    from faster_whisper import WhisperModel
    w = wave.open(wav)
    audio = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    model = WhisperModel(a.model, device=a.device, compute_type=a.compute_type)
    segs, info = model.transcribe(audio, language=a.language, word_timestamps=True, vad_filter=True,
                                  beam_size=5, condition_on_previous_text=False)
    out = []
    for s in segs:
        out.append({"start": s.start, "end": s.end, "text": s.text.strip(),
                    "words": [{"word": x.word, "start": x.start, "end": x.end, "probability": x.probability}
                              for x in (s.words or [])]})
    json.dump({"language": info.language, "segments": out}, open(os.path.join(a.workdir, "transcription_medium.json"), "w"), indent=1)
    n = sum(len(s["words"]) for s in out)
    print(f"transcribed {len(out)} segments, {n} words -> {a.workdir}/transcription_medium.json")


if __name__ == "__main__":
    main()
