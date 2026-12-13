"""Run from root. Set REFRESH=1 for a fresh Playwright recording."""

import os, subprocess as sp, sys, json, yaml, textwrap, asyncio
from pathlib import Path
import fitz


def run(*cmd):
    sp.run(list(map(str, cmd)), check=True)


def ff(*cmd):
    run("ffmpeg", "-loglevel", "error", "-y", *cmd)


def duration(path):
    return float(
        sp.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-show_entries",
                "format=duration",
                "-of",
                "csv=p=0",
                str(path),
            ]
        )
    )


def stamp(t):
    ms = round(t * 1000)
    return f"{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}"


w = Path("work/render")
w.mkdir(parents=True, exist_ok=True)
if os.getenv("REFRESH") == "1":
    os.environ.setdefault("APP_URL", "https://inkcheck-297.wavysouffle4.chatgpt.site")
    for file in ["pipelines/audit.py", "pipelines/dashboards.py", "deck/build.py"]:
        run(sys.executable, file)
s = json.load(open("video/script.json"))
voices = yaml.safe_load(open("video/voices.yaml"))
run(
    "soffice",
    "--headless",
    "--convert-to",
    "pdf",
    "--outdir",
    w,
    "deck/presentation.pptx",
)
pdf = fitz.open(w / "presentation.pdf")
subs = []
parts = []
elapsed = 0
for i, seg in enumerate(s):
    k = seg["id"]
    speaker = seg["speaker"].split()[0]
    v = voices[speaker]
    txt = seg["text"]
    base = str(w / k)
    wav = Path("video/voices") / speaker / (k + ".wav")
    if not wav.exists():
        wav = Path(base + ".wav")
        mode = os.getenv("TTS", "openai" if os.getenv("OPENAI_API_KEY") else "flite")
        if mode == "edge":
            import edge_tts

            wav = Path(base + ".mp3")
            asyncio.run(edge_tts.Communicate(txt, v[1]).save(str(wav)))
        elif mode == "openai":
            from openai import OpenAI

            OpenAI().audio.speech.create(
                model="tts-1", voice=v[2], input=txt, response_format="wav"
            ).stream_to_file(wav)
        else:
            Path(base + ".txt").write_text(txt)
            ff("-f", "lavfi", "-i", f"flite=textfile={base}.txt:voice={v[0]}", wav)
    d = duration(wav)
    length = 61 if "voices" not in wav.parts else round(d + 1)
    print(k, d, length, flush=True)
    chunks = textwrap.wrap(txt, 82)
    total = sum(map(len, chunks))
    pos = elapsed + 0.25
    for chunk in chunks:
        end = pos + (length - 0.8) * len(chunk) / total
        subs.append(
            f"{len(subs)+1}\n{stamp(pos)} --> {stamp(end)}\n{textwrap.fill(chunk,45)}\n"
        )
        pos = end
    elapsed += length
    pdf[i].get_pixmap(matrix=fitz.Matrix(2, 2)).save(base + ".png")
    inputs = ["-loop", "1", "-framerate", "5", "-i", base + ".png", "-i", wav]
    vf = "[0:v]scale=1920:1080,setsar=1[slide]"
    if "demo_clip" in seg:
        inputs += ["-i", seg["demo_clip"]]
        vf += ";[2:v]scale=1360:944,pad=1920:970:280:12:color=0x103735[demo];[slide][demo]overlay=0:0:eof_action=pass[shown]"
    else:
        vf += ";[slide]null[shown]"
    vf += f";[shown]drawbox=x=0:y=970:w=1920:h=110:color=0x092523:t=fill,drawtext=text='{seg['speaker']}  /  {seg['role']}':fontcolor=0xd6f892:fontsize=24:x=35:y=986[v]"
    ff(
        *inputs,
        "-filter_complex",
        vf,
        "-map",
        "[v]",
        "-map",
        "1:a",
        "-af",
        f"atempo={d/(length-.8)},adelay=250:all=1,apad",
        "-ar",
        "24000",
        "-ac",
        "1",
        "-c:a",
        "aac",
        "-b:a",
        "80k",
        "-t",
        length,
        "-c:v",
        "libx264",
        "-threads",
        "4",
        "-preset",
        "veryfast",
        "-crf",
        "18",
        "-pix_fmt",
        "yuv420p",
        base + ".mp4",
    )
    parts.append(f"file '{k}.mp4'")
Path("video/final_presentation.srt").write_text("\n".join(subs))
(w / "list").write_text("\n".join(parts))
ff("-f", "concat", "-safe", "0", "-i", w / "list", "-c", "copy", w / "all.mp4")
for height, suffix in [(1080, ""), (720, "_github")]:
    out = "video/final_presentation" + suffix + ".mp4"
    ff(
        "-i",
        w / "all.mp4",
        "-vf",
        f"scale=-2:{height},subtitles=video/final_presentation.srt:force_style='FontName=Liberation Sans,FontSize=10,MarginV=2,BorderStyle=3,Outline=1,BackColour=&H00132725'",
        "-c:v",
        "libx264",
        "-threads",
        "5",
        "-crf",
        "21",
        "-preset",
        "veryfast",
        "-c:a",
        "copy",
        "-movflags",
        "+faststart",
        out,
    )
    sec = duration(out)
    print(out, sec, "WARNING" if not 900 <= sec <= 960 else "OK")
    if suffix and Path(out).stat().st_size >= 95000000:
        print("Use Git LFS or a Release")
