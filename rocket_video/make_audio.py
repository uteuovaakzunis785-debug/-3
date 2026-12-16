# -*- coding: utf-8 -*-
"""Әр жолға қазақша дауыс жасап, бір дыбыс жолына жинайды + фондық музыка.

Нәтиже: build/voice.wav, build/music.wav, build/timeline.json
"""
import asyncio, json, os, subprocess, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
LANG = os.environ.get("LANG_VIDEO", "kk")
if LANG == "en":
    from script_en import LINES
else:
    from script import LINES

# Прокси сертификаты бар орталар үшін
CA = os.environ.get("TTS_CA_BUNDLE")
if CA:
    import certifi
    certifi.where = lambda: CA
import edge_tts

VOICE = os.environ.get("VOICE", "en-US-AndrewNeural" if LANG == "en" else "kk-KZ-AigulNeural")
RATE = os.environ.get("RATE", "+0%")
SR = 44100
BUILD = os.path.join(HERE, "build_en" if LANG == "en" else "build")
TTS_DIR = os.path.join(BUILD, "tts")
os.makedirs(TTS_DIR, exist_ok=True)


async def tts(text, path):
    if os.path.exists(path) and os.path.getsize(path) > 0:
        return
    for attempt in range(4):
        try:
            await edge_tts.Communicate(text, VOICE, rate=RATE).save(path)
            return
        except Exception as e:  # желі қатесі
            print("retry", attempt, e)
            await asyncio.sleep(2 * (attempt + 1))
    raise RuntimeError("TTS failed: " + text)


def load(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le",
                          "-ac", "1", "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    a = np.frombuffer(raw, dtype=np.float32).copy()
    # басы мен соңындағы тыныштықты қиып тастау
    nz = np.where(np.abs(a) > 0.01)[0]
    if len(nz):
        a = a[max(0, nz[0] - 800): nz[-1] + 1600]
    return a


def silence(sec):
    return np.zeros(int(SR * sec), dtype=np.float32)


async def main():
    jobs = []
    for i, ln in enumerate(LINES):
        if "parts" in ln:
            for j, p in enumerate(ln["parts"]):
                jobs.append(tts(p, os.path.join(TTS_DIR, f"{i:03d}_{j}.mp3")))
        else:
            jobs.append(tts(ln["tts"], os.path.join(TTS_DIR, f"{i:03d}.mp3")))
    sem = asyncio.Semaphore(4)

    async def run(j):
        async with sem:
            await j
    await asyncio.gather(*(run(j) for j in jobs))

    chunks, timeline, t = [], [], 0.0
    chunks.append(silence(0.6)); t += 0.6
    prev_scene = None
    for i, ln in enumerate(LINES):
        scene = ln["scene"]
        lead = 0.0
        if scene in ("heading", "title", "end"):
            lead = 0.8
        elif prev_scene is not None and scene != prev_scene:
            lead = 0.3
        chunks.append(silence(lead)); t += lead
        start = t
        part_times = []
        if "parts" in ln:
            for j in range(len(ln["parts"])):
                a = load(os.path.join(TTS_DIR, f"{i:03d}_{j}.mp3"))
                part_times.append(t - start)
                chunks.append(a); t += len(a) / SR
                gap = silence(max(0.0, 1.0 - len(a) / SR))
                chunks.append(gap); t += len(gap) / SR
        else:
            a = load(os.path.join(TTS_DIR, f"{i:03d}.mp3"))
            chunks.append(a); t += len(a) / SR
        tail = {"heading": 1.4, "title": 2.2, "end": 3.0}.get(scene, 0.45)
        if ln.get("phase") == "liftoff":
            tail = 2.5
        if ln.get("fact") and ln.get("text", "").startswith(("Бірінші", "Екінші", "Үшінші", "Төртінші", "Бесінші", "Fact")):
            tail = 0.8
        chunks.append(silence(tail)); t += tail
        timeline.append({"i": i, "start": start, "end": t, "parts": part_times})
        prev_scene = scene

    voice = np.concatenate(chunks)
    peak = np.max(np.abs(voice)) or 1.0
    voice = voice / peak * 0.89
    total = len(voice) / SR
    write_wav(os.path.join(BUILD, "voice.wav"), voice)
    write_wav(os.path.join(BUILD, "music.wav"), make_music(total, timeline))
    with open(os.path.join(BUILD, "timeline.json"), "w") as f:
        json.dump({"total": total, "lines": timeline}, f, ensure_ascii=False, indent=1)
    print(f"total {total:.1f}s, lines {len(timeline)}")


def write_wav(path, a):
    pcm = (np.clip(a, -1, 1) * 32767).astype("<i2").tobytes()
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "s16le", "-ar", str(SR), "-ac", "1",
                    "-i", "-", path], input=pcm, check=True)


def make_music(total, timeline):
    """Жұмсақ ғарыштық фон: баяу ауысатын аккордтар."""
    n = int(total * SR)
    t = np.arange(n) / SR
    out = np.zeros(n, dtype=np.float64)
    # Am - F - C - G (Гц)
    chords = [[220.0, 261.63, 329.63], [174.61, 220.0, 261.63],
              [196.0, 261.63, 329.63], [196.0, 246.94, 293.66]]
    seg = 8.0
    for k in range(int(total // seg) + 2):
        c = chords[k % 4]
        s0 = int(max(0, (k * seg - 1.5)) * SR)
        s1 = min(n, int((k + 1) * seg * SR + 1.5 * SR))
        if s0 >= n:
            break
        tt = t[s0:s1]
        env = np.ones_like(tt)
        fade = 2.0 * SR
        L_ = len(tt)
        r = np.arange(L_)
        env = np.minimum(1, np.minimum(r / fade, (L_ - r) / fade))
        env = np.clip(env, 0, 1)
        sig = np.zeros_like(tt)
        for f in c:
            for det in (-0.6, 0.6):
                sig += np.sin(2 * np.pi * (f + det) * tt) * 0.5
            sig += 0.25 * np.sin(2 * np.pi * f / 2 * tt)
        out[s0:s1] += sig * env
    # жылтыр «жұлдыз» дыбыстары
    rng = np.random.default_rng(3)
    for _ in range(int(total / 1.7)):
        st = rng.uniform(0, total - 2)
        f = rng.choice([880, 987.77, 1046.5, 1318.5, 1567.98])
        i0 = int(st * SR); L_ = int(1.6 * SR)
        if i0 + L_ >= n:
            continue
        tt = np.arange(L_) / SR
        out[i0:i0 + L_] += 0.35 * np.sin(2 * np.pi * f * tt) * np.exp(-tt * 3)
    lfo = 0.8 + 0.2 * np.sin(2 * np.pi * t / 11)
    out *= lfo
    out /= np.max(np.abs(out)) + 1e-9
    fade = int(3 * SR)
    out[:fade] *= np.linspace(0, 1, fade)
    out[-fade:] *= np.linspace(1, 0, fade)
    return (out * 0.9).astype(np.float32)


if __name__ == "__main__":
    asyncio.run(main())
