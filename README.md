# This is ctf-agent

## CTF 解析エージェント 使い方ガイド

### 構成概要

```
ctf-agent/
├── agent-master
├   ├── dispatch.py       # ファイル振り分けスクリプト
├── ctf-pwn/
├── ctf-rev/
├── ctf-crypto/
├── ctf-web/
├── ctf-osint/
└── ctf-forensics/
```

各エージェントは `Dockerfile` + `docker-compose.yml` + `CLAUDE.md` で構成されています。

---

## 共通の使い方

### 1. ファイルをworkspaceに配置する

```bash
# dispatch.py で自動配置（ジャンル手動指定）
python3 dispatch.py <ファイル> <ジャンル> [問題名]

# 例
python3 dispatch.py ~/Downloads/challenge pwn heap_overflow
python3 dispatch.py ~/Downloads/chall.pyc rev python_rev
python3 dispatch.py ~/Downloads/output.txt crypto rsa_easy
python3 dispatch.py ~/Downloads/photo.jpg osint station_geo
python3 dispatch.py ~/Downloads/capture.pcap forensics pcap_challenge

# エイリアス登録済みの場合
ctf challenge pwn
```

### 2. Dockerコンテナを起動する

```bash
cd ctf-<ジャンル>
docker compose run --rm <ジャンル>
```

### 3. VS CodeのClaude Codeパネルに指示を貼る

dispatch.py が出力する指示文をそのままコピーして貼るだけです。

```
/workspace/<問題名>/<ファイル> というバイナリがあります。
CLAUDE.md の手順に従ってフラグを取得してください。
```

---

## ジャンル別 起動コマンド

| ジャンル | 起動コマンド | 主なツール |
|---|---|---|
| pwn | `docker compose run --rm pwn` | pwntools, GDB, ROPgadget |
| rev | `docker compose run --rm rev` | Ghidra, radare2, angr |
| crypto | `docker compose run --rm crypto` | SageMath, RsaCtfTool |
| web | `docker compose run --rm web` | sqlmap, gobuster, tplmap |
| osint | `docker compose run --rm osint` | sherlock, exiftool, theHarvester |
| forensics | `docker compose run --rm forensics` | volatility3, tshark, binwalk |

---

## ジャンル別 指示文テンプレート

### pwn / rev

```
/workspace/<問題名>/<バイナリ> というバイナリがあります。
CLAUDE.md の手順に従ってフラグを取得してください。
```

### crypto

```
/workspace/<問題名>/ に問題ファイル（<ファイル名>）があります。
CLAUDE.md の手順に従ってフラグを取得してください。
```

### web

```
対象URLは <URL> です。
CLAUDE.md の手順に従ってフラグを取得してください。
```

### osint

```
/workspace/<問題名>/<ファイル> があります。
問題文：「（問題文をここに入力）」
CLAUDE.md の手順に従って調査してください。
```

### forensics

```
/workspace/<問題名>/<ファイル> があります。
CLAUDE.md の手順に従ってフラグを取得してください。
```

---

## イメージの再ビルド

```bash
# 個別ビルド
cd ctf-pwn && docker compose build

# 一括ビルド
for agent in ctf-pwn ctf-rev ctf-crypto ctf-web ctf-osint ctf-forensics; do
    echo "=== Building $agent ==="
    cd /home/kali/ctf/0_ctf-agent/$agent && docker compose build
done
```

---

## トラブルシューティング

| 症状 | 対処 |
|---|---|
| OAuth token has expired | VS Codeターミナルで `claude` を実行して再ログイン |
| ディスク容量不足 | `docker system prune`（`-a` なしでイメージを残す） |
| イメージが消えた | 該当エージェントのフォルダで `docker compose build` |
| コンテナ起動失敗 | `docker compose down` してから再度 `run` |
