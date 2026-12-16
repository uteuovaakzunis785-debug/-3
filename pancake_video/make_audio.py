# -*- coding: utf-8 -*-
"""Диалог дауыстары (қыз + ана), ауыз қозғалысына арналған дыбыс деңгейі, көңілді фондық музыка.

Нәтиже: build/voice.wav, build/music.wav, build/timeline.json, build/env.npy
"""
import asyncio, json, os, subprocess, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from script import LINES

CA = os.environ.get("TTS_CA_BUNDLE")
if CA:
    import certifi
    certifi.where = lambda: CA
import edge_tts

SR = 44100
FPS = 30
BUILD = os.path.join(HERE, "build")
TTS_DIR = os.path.join(BUILD, "tts")
os.makedirs(TTS_DIR, exist_ok=True)

VOICES = {
    # Қазақша тек бір әйел дауысы бар: қыз дауысы үшін оны жіңішкертіп, сәл жылдамдатамыз.
    "g": dict(voice="kk-KZ-AigulNeural", pitch="+50Hz", rate="+8%"),
    "m": dict(voice="kk-KZ-AigulNeural", pitch="-6Hz", rate="-4%"),
}


async def tts(text, spk, path):
    if os.path.exists(path) and os.path.getsize(path) > 0:
        return
    v = VOICES[spk]
    for attempt in range(5):
        try:
            await edge_tts.Communicate(text, v["voice"], pitch=v["pitch"], rate=v["rate"]).save(path)
            return
        except Exception as e:
            print("retry", attempt, e)
            await asyncio.sleep(2 * (attempt + 1))
    raise RuntimeError("TTS failed: " + text)


def load(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    a = np.frombuffer(raw, dtype=np.float32).copy()
    nz = np.where(np.abs(a) > 0.01)[0]
    if len(nz):
        a = a[max(0, nz[0] - 800): nz[-1] + 1600]
    return a


def silence(sec):
    return np.zeros(int(SR * sec), dtype=np.float32)


async def main():
    sem = asyncio.Semaphore(3)

    async def run(i, ln):
        async with sem:
            await tts(ln["tts"], ln["speaker"], os.path.join(TTS_DIR, f"{i:03d}.mp3"))
    await asyncio.gather(*(run(i, ln) for i, ln in enumerate(LINES)))

    chunks, timeline, t = [silence(0.7)], [], 0.7
    prev = None
    for i, ln in enumerate(LINES):
        sc = ln["scene"]
        lead = 0.9 if sc in ("heading",) else (0.35 if prev and sc != prev else 0.0)
        if ln.get("pour") and ln["speaker"] == "m" and not LINES[i - 1].get("pour") == ln.get("pour"):
            lead = max(lead, 0.2)
        chunks.append(silence(lead)); t += lead
        start = t
        a = load(os.path.join(TTS_DIR, f"{i:03d}.mp3"))
        chunks.append(a); t += len(a) / SR
        tail = 0.4
        if sc == "title": tail = 2.0
        if sc == "heading": tail = 1.3
        if ln.get("pour"): tail = 1.6       # құю әрекеті көрінуі үшін
        if ln.get("fry") in ("pour", "spread", "flip", "cook2", "plate"): tail = 1.4
        if ln.get("rest") and ln["speaker"] == "g": tail = 2.0
        if sc == "end" and ln["speaker"] == "m": tail = 3.0
        chunks.append(silence(tail)); t += tail
        timeline.append({"i": i, "start": start, "end": t, "voice_end": start + len(a) / SR})
        prev = sc

    voice = np.concatenate(chunks)
    voice = voice / (np.max(np.abs(voice)) or 1) * 0.89
    total = len(voice) / SR
    # ауыз үшін дыбыс деңгейі (әр кадрға)
    hop = SR // FPS
    nfr = int(total * FPS) + 2
    env = np.zeros(nfr, dtype=np.float32)
    for k in range(nfr):
        seg = voice[k * hop:(k + 1) * hop]
        if len(seg):
            env[k] = np.sqrt(np.mean(seg ** 2))
    env = env / (np.percentile(env[env > 0.01], 90) if np.any(env > 0.01) else 1)
    np.save(os.path.join(BUILD, "env.npy"), np.clip(env, 0, 1.3))
    write_wav(os.path.join(BUILD, "voice.wav"), voice)
    write_wav(os.path.join(BUILD, "music.wav"), make_music(total))
    json.dump({"total": total, "lines": timeline}, open(os.path.join(BUILD, "timeline.json"), "w"), indent=1)
    print(f"total {total:.1f}s, lines {len(timeline)}")


def write_wav(path, a):
    pcm = (np.clip(a, -1, 1) * 32767).astype("<i2").tobytes()
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "s16le", "-ar", str(SR), "-ac", "1", "-i", "-", path],
                   input=pcm, check=True)


def make_music(total):
    """Көңілді «укулеле» арпеджиосы: C – G – Am – F, 100 bpm."""
    n = int(total * SR)
    out = np.zeros(n + SR * 2)
    beat = 60 / 100 / 2  # сегізден бір нота
    chords = [[261.63, 329.63, 392.0, 523.25], [196.0, 246.94, 293.66, 392.0],
              [220.0, 261.63, 329.63, 440.0], [174.61, 220.0, 261.63, 349.23]]
    pattern = [0, 2, 1, 3, 2, 1, 3, 2]
    L_ = int(0.9 * SR)
    tt = np.arange(L_) / SR
    k = 0
    while k * beat < total:
        ch = chords[(k // 8) % 4]
        f = ch[pattern[k % 8]]
        tone = (np.sin(2 * np.pi * f * tt) + 0.4 * np.sin(4 * np.pi * f * tt) + 0.15 * np.sin(6 * np.pi * f * tt))
        tone *= np.exp(-tt * 5) * (1 - np.exp(-tt * 300))
        s = int(k * beat * SR)
        out[s:s + L_] += tone * (0.9 if k % 2 == 0 else 0.6)
        if k % 8 == 0:  # бас
            fb = ch[0] / 2
            bass = np.sin(2 * np.pi * fb * tt) * np.exp(-tt * 2.5)
            out[s:s + L_] += bass * 0.8
        k += 1
    out = out[:n]
    out /= np.max(np.abs(out)) + 1e-9
    fade = int(2 * SR)
    out[:fade] *= np.linspace(0, 1, fade)
    out[-fade:] *= np.linspace(1, 0, fade)
    return (out * 0.9).astype(np.float32)


if __name__ == "__main__":
    asyncio.run(main())
