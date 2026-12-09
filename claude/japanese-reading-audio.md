# Day files and audio: where the rules are, and what goes wrong

The rules live in the repository docs; follow those, not this note:

- `docs/day-format.md`: day file keys, ruby, sentence splitting, the `say` rules, `voices`, the picture entry.
- `docs/audio.md`: set-up (`tools/setup_tts.sh`, VOICEVOX engine in `~/opt/voicevox`), recording both voices,
  hosting on GitHub Pages, the live check.
- `PROMPT.md`: the daily task, step by step.

Voices: `gongitsune` (Kokoro-82M `jf_gongitsune`, `tools/gen_audio.py`) and `ryusei` (VOICEVOX:青山龍星, style 13,
`tools/gen_audio_voicevox.py`). `ryusei` replaced Kokoro's `tebukuro` on 2026-12-09.

## Things that went wrong before (2026-12-09)

- `python3` on this Mac is 3.13 and there was no ffmpeg. `.venv` was built from uv's Python 3.12 and ffmpeg was
  put into `.venv` from `imageio-ffmpeg`; `docs/audio.md` has the commands.
- 2026-12-09 was built with `tools/build_mimi1.py`, not `build_day.py`, so it has no `lessons/2026-12-09.json` and its
  reading fixes were made in the day file directly. It started with `"voices": []`, and `attach_audio.py` attaches
  only the voices listed there, so the list had to be set first.
- `check_readings.py` found 13 misreadings in 2,721 characters: 闇夜 (anya), 水うち際 (mizu uchi sai), 幾箇か
  (ikukano), 戦の歌 (sen no uta), kana ぎんしょう (ginshiyō), 今日 in context (konnichi), じゅのう and いたじき split
  wrongly. Kana is not always safer than kanji: ぎんしょう and じゅのう were fixed by going back to 吟誦 and 受納.
- VOICEVOX has its own dictionary. Check doubtful lines with the engine's `audio_query` kana (command in
  `docs/audio.md`); on 2026-12-09 it also misread 幾箇か and 闇夜.
- With the engine started in the background, a bare `wait` never returns. Wait for the recorders' PIDs.
- Another session may be working in the same checkout. Fetch before starting, and before committing.
