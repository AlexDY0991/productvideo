"""Background music for the article (Jimeng SeedMusic 1.0, instrumental).

python3 build/jimeng/music.py [ceiling]   -> assets/raw/music/M_v1.*, M_v2.* (two takes of the same brief)
A take whose quote is above `ceiling` credits (default 60) stops before anything is generated.
"""
import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from scenes_round1 import CLI, PID  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "assets" / "raw" / "music"
DURATION = 150
PROMPT = ("纯音乐，没有人声，没有歌词。温暖、轻快、充满希望的旅程感配乐，用于品牌年度回顾：一架个人飞行器在微缩黏土世界里一站一站地飞行。"
          "开头：轻柔的钢琴和拨弦弦乐，钟琴点缀，节奏轻快，约 100 BPM；"
          "中段：加入温暖的原声吉他、轻打击乐和手拍，像旅途中不断前进，充满好奇和喜悦；"
          "后段：弦乐和圆号渐强，旋律舒展上扬，有飞向高空、穿过云海的开阔感；"
          "结尾：干净地收束在一个温暖明亮的长和弦上，自然淡出，不要突然切断。整体干净、精致、有电影感。")


def take(v: int, ceiling: int) -> dict:
    cmd = [CLI, "node", "create", "audio", "--project-id", PID, "--mode", "music", "--model", "seed_music_1.0",
           "--duration", str(DURATION), "--prompt", PROMPT, "--title", f"M_v{v}", "--run", "--wait",
           "--credit-ceiling", str(ceiling), "--non-interactive", "--format", "json"]
    p = subprocess.run(cmd, capture_output=True, text=True)
    try:
        return {"key": f"M_v{v}", "resp": json.loads(p.stdout)}
    except ValueError:
        return {"key": f"M_v{v}", "resp": {"ok": False, "raw": p.stdout[-400:], "stderr": p.stderr[-400:]}}


if __name__ == "__main__":
    ceiling = int(sys.argv[1]) if len(sys.argv) > 1 else 60
    OUT.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(2) as ex:
        res = list(ex.map(lambda v: take(v, ceiling), (1, 2)))
    log = OUT / "_submit.jsonl"
    log.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in res))
    for r in res:
        d = r["resp"]
        print(r["key"], d.get("ok"), json.dumps(d.get("error"), ensure_ascii=False)[:300])
