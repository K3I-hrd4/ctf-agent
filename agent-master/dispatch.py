#!/usr/bin/env python3
"""
CTF問題ファイル手動振り分けスクリプト
使い方: python3 dispatch.py <ファイル> <ジャンル> [問題名]

例:
  python3 dispatch.py challenge         pwn
  python3 dispatch.py challenge.bin     rev
  python3 dispatch.py output.txt        crypto  rsa_problem
  python3 dispatch.py index.php         web     sqli_challenge
  python3 dispatch.py photo.jpg         osint   station_geo
"""

import sys
import shutil
from pathlib import Path

# ===== 設定 =====
BASE = Path("/home/kali/ctf-agent")
WORKSPACES = {
    "pwn":    BASE / "ctf-pwn/workspace",
    "rev":    BASE / "ctf-rev/workspace",
    "crypto": BASE / "ctf-crypto/workspace",
    "web":    BASE / "ctf-web/workspace",
    "osint":  BASE / "ctf-osint/workspace",
    "forensics":  BASE / "ctf-forensics/workspace",
}
GENRES = list(WORKSPACES.keys())

# ===== Claude Codeへの指示文テンプレート =====
PROMPTS = {
    "pwn": lambda name, fname: f"""\
/ctf-pwn/workspace/{name}/ に{fname} というファイルがあります。
CLAUDE.md の手順に従ってフラグを取得してください。""",

    "rev": lambda name, fname: f"""\
/ctf-rev/workspace/{name}/に{fname} というファイルがあります。
CLAUDE.md の手順に従ってフラグを特定してください。""",

    "crypto": lambda name, fname: f"""\
/ctf-crypto/workspace/{name}/ に問題ファイル（{fname}）があります。
CLAUDE.md の手順に従ってフラグを取得してください。""",

    "web": lambda name, fname: f"""\
/ctf-web/workspace/{name}/ にソースファイル（{fname}）があります。
対象URL: （ここにURLを入力）
CLAUDE.md の手順に従ってフラグを取得してください。""",

    "osint": lambda name, fname: f"""\
/ctf-OSINT/ctf-pwn/workspace/{name}/{fname} があります。
問題文：「（ここに問題文を入力）」
CLAUDE.md の手順に従って調査してください。""",

    "forensics": lambda name, fname: f"""\
/ctf-forensics/workspace/{name}/ に問題ファイル（{fname}）があります。
CLAUDE.md の手順に従ってフラグを取得してください。""",
}

def usage():
    print(__doc__)
    print(f"ジャンル一覧: {' | '.join(GENRES)}")
    sys.exit(1)

def dispatch(file_path: Path, genre: str, problem_name: str = None):
    if not file_path.exists():
        print(f"[ERROR] ファイルが見つかりません: {file_path}")
        sys.exit(1)

    if genre not in GENRES:
        print(f"[ERROR] 不明なジャンル: {genre}")
        print(f"        使えるジャンル: {' | '.join(GENRES)}")
        sys.exit(1)

    # 問題名が未指定ならファイル名から生成
    name = problem_name or file_path.stem

    # 配置先ディレクトリを作成
    dest_dir = WORKSPACES[genre] / name
    dest_dir.mkdir(parents=True, exist_ok=True)

    # ファイルをコピー
    dest = dest_dir / file_path.name
    shutil.copy2(file_path, dest)

    # 結果表示
    print(f"\n{'='*52}")
    print(f"  ファイル : {file_path.name}")
    print(f"  ジャンル : {genre.upper()}")
    print(f"  問題名   : {name}")
    print(f"  配置先   : {dest}")
    print(f"{'='*52}")
    print(f"\n【Claude Codeへの指示文】\n")
    print(PROMPTS[genre](name, file_path.name))
    print()

if __name__ == "__main__":
    args = sys.argv[1:]

    if len(args) < 2:
        usage()

    dispatch(
        file_path    = Path(args[0]),
        genre        = args[1].lower(),
        problem_name = args[2] if len(args) >= 3 else None,
    )