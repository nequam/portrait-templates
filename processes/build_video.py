#!/usr/bin/env python3
"""Build a subtitled slideshow video from a song MP3.

Generic reference implementation of the process described in
mp3-to-mp4-song-video.md. Self-contained: one machine, local tools only.

Inputs: a song MP3, the song's TRUE lyrics as a text file, and a set of
still images (five works well). Whisper (faster-whisper, local) supplies
word-level timings only -- the subtitle text is always the supplied
lyrics, never Whisper's guess at the words. Output is a vertical MP4
(720x1280, H.264 High / yuv420p, 12 fps) with Ken Burns motion on the
stills and the subtitles burned in, plus a sidecar .srt and a cached
.whisper.json transcript (reused on reruns; delete to re-transcribe).

Usage:
  build_video.py --mp3 song.mp3 --lyrics-file lyrics.txt \
      --images img1 img2 img3 img4 img5 --out out.mp4
  add --max-seconds 45 for a short test clip.

Requires: Python 3, ffmpeg, ffprobe, and the faster-whisper package.
Exit 0 only when the MP4 exists and ffprobe shows both a video and an
audio stream.
"""
import argparse
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

# Subtitle offset in seconds, applied to every cue. Whisper cue starts
# tend to land slightly late against the vocals; -0.5s was chosen by
# rendering A/B proof clips at -0.5 / 0 / +0.5 and watching which landed
# with the singing. Tune it if subtitles feel late or early.
SUBTITLE_OFFSET = -0.5


def transcribe(mp3: Path, cache: Path, model_name: str) -> dict:
    if cache.exists():
        print(f"whisper: reusing cached transcript {cache}")
        return json.loads(cache.read_text())
    from faster_whisper import WhisperModel
    model = WhisperModel(model_name, device="cpu", compute_type="int8")
    segments, info = model.transcribe(str(mp3), word_timestamps=True,
                                      vad_filter=False)
    words = [{"word": w.word, "start": w.start, "end": w.end}
             for s in segments for w in (s.words or [])]
    if not words:
        raise RuntimeError("whisper returned no word timestamps")
    result = {"words": words, "language": info.language}
    cache.write_text(json.dumps(result, indent=1))
    print(f"whisper: {len(words)} words, cached {cache}")
    return result


def norm(word: str) -> str:
    return re.sub(r"[^a-z0-9']", "", word.lower()).strip("'")


def lyric_lines(lyrics: str) -> list:
    lines = []
    for raw in lyrics.splitlines():
        line = raw.strip()
        if not line or re.fullmatch(r"\[.*\]", line):
            continue
        lines.append(line)
    return lines


def align(lines: list, words: list, duration: float) -> list:
    """Match lyric tokens to Whisper words in sequence; line timing from
    the matched words, unmatched lines interpolated between neighbours."""
    heard = [(norm(w["word"]), float(w["start"]), float(w["end"]))
             for w in words if norm(w["word"])]
    spans = []          # (start, end) or None per line
    cursor = 0
    for line in lines:
        tokens = [norm(t) for t in line.split() if norm(t)]
        matched = []
        probe = cursor
        for tok in tokens:
            # search a small window ahead for this token
            for j in range(probe, min(probe + 12, len(heard))):
                if heard[j][0] == tok:
                    matched.append(heard[j])
                    probe = j + 1
                    break
        if matched:
            spans.append((matched[0][1], matched[-1][2]))
            cursor = probe
        else:
            spans.append(None)
    # interpolate gaps
    known = [i for i, s in enumerate(spans) if s]
    if not known:
        raise RuntimeError("alignment failed: no lyric line matched the transcript")
    for i in range(len(spans)):
        if spans[i]:
            continue
        prev = max([k for k in known if k < i], default=None)
        nxt = min([k for k in known if k > i], default=None)
        lo = spans[prev][1] if prev is not None else 0.0
        hi = spans[nxt][0] if nxt is not None else duration
        n_gap = (nxt if nxt is not None else len(spans)) - (prev if prev is not None else -1) - 1
        step = max(hi - lo, 0.0) / max(n_gap, 1)
        offset = i - (prev if prev is not None else -1) - 1
        spans[i] = (lo + step * offset, lo + step * (offset + 1))
    cues = []
    for line, (start, end) in zip(lines, spans):
        end = max(end, start + 0.8)
        cues.append((start, min(end, duration), line))
    # keep cues monotonic and non-overlapping
    for i in range(1, len(cues)):
        if cues[i][0] < cues[i - 1][1]:
            s, e, t = cues[i]
            cues[i] = (cues[i - 1][1], max(e, cues[i - 1][1] + 0.8), t)
    return cues


def srt_time(t: float) -> str:
    ms = int(round(t * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def write_srt(cues: list, path: Path) -> None:
    out = []
    for i, (start, end, text) in enumerate(cues, 1):
        out.append(f"{i}\n{srt_time(start)} --> {srt_time(end)}\n{text}\n")
    path.write_text("\n".join(out))


def probe_duration(path: Path) -> float:
    r = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "csv=p=0", str(path)], capture_output=True, text=True, check=True)
    return float(r.stdout.strip())


def render(images: list, mp3: Path, srt: Path, out: Path,
           duration: float) -> None:
    n = len(images)
    fade = 1.0
    seg = duration / n
    # Pre-scale each still ONCE to 1440x2560 (2x the output) so zoompan
    # has headroom for the Ken Burns motion. Scaling per frame in the
    # filter chain is dramatically slower, so stills are baked first.
    tmp = Path(tempfile.mkdtemp(prefix="song-video-"))
    stills = []
    for i, img in enumerate(images):
        still = tmp / f"still{i}.png"
        subprocess.run(
            ["ffmpeg", "-y", "-v", "error", "-i", str(img),
             "-vf", "scale=1440:2560:force_original_aspect_ratio=increase,"
                    "crop=1440:2560",
             "-frames:v", "1", str(still)], check=True)
        stills.append(still)
    inputs = []
    for still in stills:
        inputs += ["-i", str(still)]
    inputs += ["-i", str(mp3)]
    frames = max(int(round((seg + fade) * 12)), 2)
    span = frames - 1
    filters = []
    for i in range(n):
        effect = i % 4
        if effect == 0:      # slow zoom in
            zp = (f"z='1+0.10*on/{span}':x='iw/2-(iw/zoom/2)':"
                  f"y='ih/2-(ih/zoom/2)'")
        elif effect == 1:    # slow pan right at fixed zoom
            zp = (f"z='1.15':x='(iw-iw/zoom)*on/{span}':"
                  f"y='(ih-ih/zoom)/2'")
        elif effect == 2:    # slow zoom out
            zp = (f"z='1.10-0.10*on/{span}':x='iw/2-(iw/zoom/2)':"
                  f"y='ih/2-(ih/zoom/2)'")
        else:                # slow pan left at fixed zoom
            zp = (f"z='1.15':x='(iw-iw/zoom)*(1-on/{span})':"
                  f"y='(ih-ih/zoom)/2'")
        filters.append(
            f"[{i}:v]zoompan={zp}:d={frames}:s=720x1280:fps=12,"
            f"format=yuv420p,settb=AVTB[v{i}]")
    label = "v0"
    for i in range(1, n):
        offset = seg * i - fade / 2
        filters.append(
            f"[{label}][v{i}]xfade=transition=fade:duration={fade}:"
            f"offset={offset:.3f}[x{i}]")
        label = f"x{i}"
    srt_esc = str(srt).replace("\\", "/").replace(":", "\\:").replace("'", "\\'")
    style = ("FontName=DejaVu Sans,FontSize=15,Bold=1,PrimaryColour=&HFFFFFF,"
             "OutlineColour=&H80000000,BorderStyle=3,Outline=2,Shadow=0,"
             "Alignment=2,MarginV=90")
    # Pin yuv420p AFTER the subtitles filter: the filter can otherwise
    # hand the encoder a yuv444p stream, which some platforms reject.
    filters.append(f"[{label}]subtitles='{srt_esc}':force_style='{style}',format=yuv420p[vout]")
    cmd = ["ffmpeg", "-y", "-v", "error", *inputs,
           "-filter_complex", ";".join(filters),
           "-map", "[vout]", "-map", f"{n}:a",
           "-t", f"{duration:.3f}",
           "-c:v", "libx264", "-pix_fmt", "yuv420p", "-profile:v", "high",
           "-preset", "veryfast", "-crf", "26",
           "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart",
           str(out)]
    subprocess.run(cmd, check=True)


def main() -> int:
    ap = argparse.ArgumentParser(prog="build_video.py")
    ap.add_argument("--mp3", required=True)
    ap.add_argument("--lyrics-file", required=True)
    ap.add_argument("--images", nargs="+", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--whisper-model", default="base",
                    help="faster-whisper model name or path (default: base)")
    ap.add_argument("--max-seconds", type=float,
                    help="test clips only: trim audio/subtitles to this length")
    args = ap.parse_args()

    mp3 = Path(args.mp3)
    lyrics = Path(args.lyrics_file).read_text()
    images = [Path(p) for p in args.images]
    for p in [mp3, *images]:
        if not p.exists():
            print(f"error: missing {p}", file=sys.stderr)
            return 2
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)

    duration = probe_duration(mp3)
    work_mp3 = mp3
    if args.max_seconds and args.max_seconds < duration:
        work_mp3 = out.with_suffix(".clip.mp3")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(mp3),
                        "-t", str(args.max_seconds), "-c", "copy",
                        str(work_mp3)], check=True)
        duration = probe_duration(work_mp3)

    transcript = transcribe(work_mp3, out.with_suffix(".whisper.json"),
                            args.whisper_model)
    cues = align(lyric_lines(lyrics), transcript["words"], duration)
    cues = [(max(s + SUBTITLE_OFFSET, 0.0), max(e + SUBTITLE_OFFSET, 0.8), t)
            for s, e, t in cues]
    cues = [c for c in cues if c[0] < duration]
    srt = out.with_suffix(".srt")
    write_srt(cues, srt)
    print(f"{len(cues)} subtitle cues, first at {cues[0][0]:.1f}s")
    render(images, work_mp3, srt, out, duration)

    r = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "stream=codec_type",
         "-of", "csv=p=0", str(out)], capture_output=True, text=True, check=True)
    kinds = r.stdout.split()
    if "video" not in kinds or "audio" not in kinds:
        print(f"error: output streams {kinds}", file=sys.stderr)
        return 1
    print(f"ok: {out} {out.stat().st_size} bytes, "
          f"{probe_duration(out):.1f}s, streams {kinds}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
