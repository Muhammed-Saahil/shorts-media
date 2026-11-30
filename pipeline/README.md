# Shorts pipeline

Source for the two faceless YouTube channels: Unity + Unreal Daily Tech Tips and StoryZone.

- `short1/render.py`: shared tech-Short helpers (background, nodes, wires, captions).
- `dayN/`: one tech Short per day. Files: `tech.json` (script), `tts.py` (Kokoro voice), `tech.py` (frames).
- `epN/`: one StoryZone episode per folder. Files: `ep.json` (cast and lines), `voices.py`, `music.py`, `movie.py`. Later episodes import helpers from `ep3/movie.py`.
- `b3d/`: Blender 3D experiment.

Rendered videos live in `videos/DATE/`. Model files (kokoro.onnx, voices.bin) and audio/video intermediates are not committed.

Typical run:

```
python3 tts.py tech.json tech
python3 tech.py preview
python3 tech.py scenes 0 2 4 6 & python3 tech.py scenes 1 3 5 7
python3 voices.py ep.json && python3 music.py warm
python3 movie.py preview && python3 movie.py render 0 4
```
