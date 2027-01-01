"""Filter the song collection by one style, optionally requiring standard status."""
import argparse
from pathlib import Path
import tomllib

STYLES = ("ヲタ芸", "関東打ち", "特殊打ち")

def matches(song, style, standard=False):
    for key in ("style", "standard"):
        values = song.get(key, [])
        if not isinstance(values, list) or any(v not in STYLES for v in values):
            raise ValueError(f"{key} 格式或打法错误 {values!r}")
    if not set(song.get("standard", [])) <= set(song.get("style", [])):
        raise ValueError("standard 必须是 style 的子集")
    return style in song.get("standard" if standard else "style", [])

def main():
    parser = argparse.ArgumentParser(description="打ち曲帳 · 按打法筛选")
    parser.add_argument("style", choices=STYLES)
    parser.add_argument("--standard", action="store_true", help="仅显示指定打法的定番")
    args = parser.parse_args()
    seen = set()
    for path in sorted(Path(__file__).parent.glob("songs/*.toml")):
        for i, song in enumerate(tomllib.loads(path.read_text(encoding="utf-8"))["song"], 1):
            key = song["title"], song["artist"], song.get("version", "")
            if key in seen:
                parser.error(f"{path} 重复条目 {key}")
            seen.add(key)
            try:
                if matches(song, args.style, args.standard):
                    print(path.name, *key, song.get("bpm", "未知"), sep=" | ")
            except ValueError as exc:
                parser.error(f"{path} 第 {i} 条 {exc}")

if __name__ == "__main__":
    main()
