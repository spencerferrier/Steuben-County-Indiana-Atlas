# The 60-second montage

A short video made from the rides, in two shapes, 1080 by 1920 and 1920 by 1080, at 30 frames a second. Every scene is drawn by the ride's own code.

- `config.js` holds the shots, times, captions, and cameras. Edit it first.
- `montage.js` draws one frame. `render.js` renders them all and joins them.
- `sound.py` makes the soundtrack of rail joints, whistles, and a street car bell. It is calculated, not recorded.

```
python3 ride/video/sound.py
node ride/video/render.js --format vertical --out out
node ride/video/render.js --format wide --out out
node ride/video/render.js --format wide --scale 0.5 --stills 2,8,17 --out out
```

It needs Node with Playwright, ffmpeg, and Python with numpy. For a voiceover, save your own mix as `audio.wav` here and render again. For a silent video, delete `audio.wav`.

A finished frame is kept in the output folder and is not drawn again, so delete the `frames` folder after a change.

Two photographs appear, the Steubenville postcard and Lake James car number 3. Their rights have not been confirmed.
