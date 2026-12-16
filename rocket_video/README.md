# 🚀 Зымыран қалай пайда болды және ғарышқа қалай ұшады?

Қазақ тіліндегі ғылыми-танымдық видео (1920×1080, ~6 мин): дауыс, субтитр, анимация, фондық музыка.

## Қайта жасау
```bash
pip install edge-tts pillow numpy      # + ffmpeg
python3 make_audio.py                   # дауыс (kk-KZ-AigulNeural) + музыка + timeline
./build_all.sh                          # кадрлар → zymyran.mp4
```
- Мәтінді өзгерту: `script.py` (`text` — экранда, `tts` — дауыста).
- Ер адам дауысы: `VOICE=kk-KZ-DauletNeural python3 make_audio.py` (алдымен `build/tts` папкасын өшіріңіз).
- Бір кадрды тексеру: `python3 render.py --frames 10,60,120`.
- Ағылшынша нұсқа: `LANG_VIDEO=en python3 make_audio.py && LANG_VIDEO=en ./build_all.sh` → `zymyran_en.mp4` (дауыс: en-US-AndrewNeural).
