# -*- coding: utf-8 -*-
import subprocess, os, sys
EDGE = os.path.expanduser("~/.local/bin/edge-tts.exe")
FF = r"D:/ffmpeg-master-latest-win64-gpl/bin/ffmpeg.exe"
OUT = "tts"
os.makedirs(OUT, exist_ok=True)

voices = ["en-US-AriaNeural","en-US-GuyNeural","en-US-JennyNeural","en-US-ChristopherNeural",
          "en-US-EricNeural","en-US-MichelleNeural","en-US-AnaNeural","en-US-SteffanNeural"]

jobs = []
# positives
for v in voices:
    jobs.append((v, "Hey Google.", f"pos_hey_google_{v}"))
for v in ["en-US-AriaNeural","en-US-GuyNeural"]:
    jobs.append((v, "Hey Google, what's the weather like today?", f"pos_hey_google_sentence_{v}"))
# negatives: near words
for v in ["en-US-AriaNeural","en-US-GuyNeural","en-US-JennyNeural"]:
    for text, tag in [("OK Google.", "ok_google"), ("Hey Siri.", "hey_siri"), ("Hi Google.", "hi_google"),
                      ("Hey good girl.", "hey_good_girl"), ("Hey Goo.", "hey_goo"), ("Hey Googleplex.", "hey_googleplex"),
                      ("Hey boogle.", "hey_boogle"), ("A Google search.", "a_google_search")]:
        jobs.append((v, text, f"neg_{tag}_{v}"))
# neutral English paragraph
para = ("The quick brown fox jumps over the lazy dog. Today is a beautiful day in the city of Seattle, "
        "where engineers often gather to discuss software design, artificial intelligence and voice assistants. "
        "People enjoy drinking coffee in the morning while reading the newspaper and listening to the radio. "
        "Later in the afternoon they might take a walk in the park, watch a movie, or cook dinner with their family. "
        "Tomorrow the weather will probably be cloudy with a light rain in the evening, so remember to bring an umbrella.")
for v in ["en-US-AriaNeural","en-US-GuyNeural","en-US-JennyNeural"]:
    jobs.append((v, para, f"neg_neutral_en_{v}"))
# Chinese negatives
for text, tag in [("小爱同学", "xiaoai"), ("小智小智", "xiaozhi"), ("你好小智", "nihaoxiaozhi")]:
    jobs.append(("zh-CN-XiaoxiaoNeural", text, f"neg_zh_{tag}"))

for voice, text, name in jobs:
    mp3 = f"{OUT}/{name}.mp3"; pcm = f"{OUT}/{name}.pcm"
    if not os.path.exists(pcm):
        r = subprocess.run([EDGE, "--voice", voice, "--text", text, "--write-media", mp3], capture_output=True)
        if r.returncode != 0:
            print("TTS FAIL", name, r.stderr.decode("utf-8","ignore")[:150]); continue
        subprocess.run([FF, "-y", "-loglevel", "error", "-i", mp3, "-ar", "16000", "-ac", "1", "-f", "s16le", pcm], check=True)
    print("OK", name, os.path.getsize(pcm))
