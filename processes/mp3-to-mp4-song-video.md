# Process: MP3 → MP4 Song Video

Turn a song into a vertical video: still images in slow Ken Burns motion, the song as the audio track, and the **true lyrics** as burned-in subtitles timed from a Whisper transcription.

Developed and used for a series of AI-generated songs published as subtitled videos. Everything runs locally on one machine.

## Inputs

- One song as an MP3
- The song's true lyrics as text (one line per lyric line; section markers like `[Chorus]` are ignored)
- A set of still images for the song — five works well for a typical 3-minute song

## Output

- One MP4: 720×1280 (vertical), H.264 High profile, yuv420p, 12 fps, CRF 26, AAC 160k audio, faststart
- A sidecar `.srt` with the aligned subtitle cues
- A cached `.whisper.json` transcript, reused on reruns (delete it to re-transcribe)

## Steps

1. **Transcribe with Whisper, word timestamps on.** Use a local Whisper implementation (the reference script uses faster-whisper, base model, int8 on CPU). Only the *timings* are taken from Whisper — never its guess at the words. Cache the transcript next to the output.
2. **Align the true lyrics to the timings.** Match each lyric line's words, in sequence, against the transcribed words (small look-ahead window per word). A line starts at its first matched word and ends at its last. Lines that don't match are interpolated between their matched neighbours. Force cues monotonic and non-overlapping, minimum 0.8s each, and write the `.srt`.
3. **Apply a subtitle offset.** Whisper cue starts tend to land slightly late against the vocals. The offset in the reference script is **−0.5s** (every cue half a second earlier), chosen by rendering A/B proof clips at −0.5 / 0 / +0.5 and watching which landed with the singing. Treat it as a tunable: if subtitles feel late, shift earlier.
4. **Pre-scale the stills once, to 2× output (1440×2560).** The zoom/pan filter needs headroom. Scaling per frame inside the filter chain is dramatically slower — bake the stills first.
5. **Ken Burns motion.** Each still gets a slow move, cycling: zoom in → pan right → zoom out → pan left. Segments are the song duration divided by the image count, joined with 1-second crossfades.
6. **Burn the subtitles in and render with ffmpeg.** Subtitle style: white bold text on a translucent black box, bottom-centre (the reference script uses DejaVu Sans; any clean sans works). Encode with the output spec above.
7. **Verify.** The run only counts as success if the output exists and ffprobe shows **both** a video and an audio stream.

## Pitfalls (each one cost a real render)

- **Pixel format.** The subtitle burn-in filter can hand the encoder a yuv444p stream. Some platforms reject 4:4:4 outright. Pin `yuv420p` and H.264 High profile *after* the subtitle filter.
- **Frozen stills look dead.** A static slideshow reads as broken next to videos whose images drift. The gentle motion is not decoration; it's the difference. It costs bitrate: roughly 15 MB vs 9 MB for a full song at CRF 26.
- **Whisper's words are not the lyrics.** Singing, names, and invented words all transcribe badly. The lyrics you supply are the text; Whisper only supplies the clock.
- **Frame rate.** 12 fps is plenty for slow stills motion and keeps files small.

## Reference implementation

[`build_video.py`](build_video.py) — generic version: takes `--mp3`, `--lyrics-file`, `--images`, and `--out`. Requires Python 3, ffmpeg/ffprobe, and the `faster-whisper` package.

```
python3 build_video.py --mp3 song.mp3 --lyrics-file lyrics.txt \
    --images img1.png img2.png img3.png img4.png img5.png \
    --out song.mp4 [--max-seconds 45]   # short test clips
```

Render a short test clip first (`--max-seconds 45`) and check subtitle timing against the vocals before committing to a full render.
