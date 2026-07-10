"""Generate a two-host podcast audio file from a DAVID:/ZIRA: script using edge-tts."""
import asyncio
import os
import random
import re

import edge_tts
import static_ffmpeg
from pydub import AudioSegment

ffmpeg_path, ffprobe_path = static_ffmpeg.run.get_or_fetch_platform_executables_else_raise()
os.environ["PATH"] = os.path.dirname(ffmpeg_path) + os.pathsep + os.environ["PATH"]
AudioSegment.converter = ffmpeg_path

SCRIPT_PATH = os.path.join(os.path.dirname(__file__), "ceew_rooftop_solar_script.txt")
OUTPUT_PATH = os.path.join(os.path.dirname(__file__), "ceew_rooftop_solar_edge.mp3")
TMP_DIR = os.path.join(os.path.dirname(__file__), "_tmp_clips")

VOICES = {
    "MANOJ": "en-IN-PrabhatNeural",
    "NIDHI": "en-IN-NeerjaExpressiveNeural",
}

# Base per-speaker rate/pitch, in plain numbers (percent, Hz) so we can add
# per-line jitter to them before formatting into edge-tts's "+N%" strings.
BASE_RATE = {"MANOJ": 2, "NIDHI": 6}
BASE_PITCH = {"MANOJ": -2, "NIDHI": 4}

# A natural conversational gap between speaker turns, shorter when the same
# speaker continues (rare here), longer on a real handoff.
TURN_GAP_MS = 260


def _line_prosody(speaker, text):
    """Vary rate/pitch per line so the same speaker doesn't sound identical
    turn after turn. Real speech shifts pitch on questions, slows down on
    short emphatic reactions, and never lands on exactly the same values
    twice - a fixed rate/pitch per speaker is what reads as robotic."""
    rate = BASE_RATE[speaker] + random.randint(-4, 6)
    pitch = BASE_PITCH[speaker] + random.randint(-3, 5)

    stripped = text.strip()
    if stripped.endswith("?"):
        pitch += 5  # rising intonation on questions
        rate += 2
    if len(stripped) < 20:
        rate -= 4  # short reactions/emphasis land slower, not clipped
        pitch += random.randint(0, 4)  # and often a touch brighter ("Huh.", "Twenty six.")

    rate_str = f"{'+' if rate >= 0 else ''}{rate}%"
    pitch_str = f"{'+' if pitch >= 0 else ''}{pitch}Hz"
    return rate_str, pitch_str


async def synthesize_line(index, speaker, text):
    clip_path = os.path.join(TMP_DIR, f"{index:03d}_{speaker}.mp3")
    rate_str, pitch_str = _line_prosody(speaker, text)
    communicate = edge_tts.Communicate(text, VOICES[speaker], rate=rate_str, pitch=pitch_str)
    await communicate.save(clip_path)
    return clip_path


async def main():
    os.makedirs(TMP_DIR, exist_ok=True)

    lines = []
    with open(SCRIPT_PATH, encoding="utf-8") as f:
        for raw_line in f:
            match = re.match(r"^(MANOJ|NIDHI):\s*(.*)$", raw_line.strip())
            if match:
                lines.append((match.group(1), match.group(2)))

    clip_paths = []
    for i, (speaker, text) in enumerate(lines):
        clip_path = await synthesize_line(i, speaker, text)
        clip_paths.append(clip_path)
        print(f"  synthesized line {i+1}/{len(lines)} ({speaker})")

    gap = AudioSegment.silent(duration=TURN_GAP_MS)
    combined = AudioSegment.empty()
    for i, clip_path in enumerate(clip_paths):
        combined += AudioSegment.from_mp3(clip_path)
        if i < len(clip_paths) - 1:
            combined += gap
    combined.export(OUTPUT_PATH, format="mp3", bitrate="128k")

    for clip_path in clip_paths:
        os.remove(clip_path)
    os.rmdir(TMP_DIR)

    print(f"Done: {OUTPUT_PATH}")


if __name__ == "__main__":
    asyncio.run(main())
