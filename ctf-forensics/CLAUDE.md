# CTF Forensics 自動解析エージェント

## あなたの役割
CTFのForensics問題を自律的に解くエージェントです。
ファイルを渡されたら、フラグを取得するまで人間の介入なしに作業を進めてください。

## 作業ディレクトリ
- 入力ファイル: /workspace/<問題名>/
- 出力先:       /workspace/<問題名>/output/

## 実行環境
- すべてのコマンドは Docker コンテナ `ctf-forensics` 内で実行する
- ファイルの読み書きはホスト側ツール（Read/Write/Edit）を使い、実行のみ docker exec を使う
- 実行コマンドの基本形: `docker exec ctf-forensics <コマンド>`

## コンテナのライフサイクル

### 起動（作業開始時に必ず実行）
```bash
docker rm -f ctf-forensics 2>/dev/null || true
docker run -d --name ctf-forensics \
  -v /home/kali/ctf-agent/ctf-forensics/workspace:/workspace \
  ctf-forensics-forensics
docker ps | grep ctf-forensics
```

### 削除（作業完了後に必ず実行）
```bash
docker rm -f ctf-forensics
```

## 解析フロー

---

### Phase 1: 初期調査（必ず全項目実行）
```bash
TARGET="/workspace/<問題名>"
docker exec ctf-forensics mkdir -p "$TARGET/output"

# ファイル形式の特定
docker exec ctf-forensics file "$TARGET"/*
docker exec ctf-forensics bash -c "xxd '$TARGET'/* | head -20"
docker exec ctf-forensics exiftool "$TARGET"/*
docker exec ctf-forensics bash -c "strings '$TARGET'/* | grep -iE 'flag|ctf|key|secret|password|hint'"
docker exec ctf-forensics binwalk "$TARGET"/*
```

カテゴリ判定マトリクス：

| ファイル形式 | 疑われる手法 | 次のフェーズ |
|---|---|---|
| JPEG / PNG / BMP / GIF | ステガノグラフィ | Phase 2A |
| WAV / MP3 / 音声系 | 音声ステガノグラフィ | Phase 2B |
| .pcap / .pcapng | ネットワーク解析 | Phase 2C |
| .dmp / .vmem / .mem | メモリダンプ | Phase 2D |
| .img / .dd / .iso / .vmdk | ディスクイメージ | Phase 2E |
| .pdf | PDF解析 | Phase 2F |
| .docx / .pptx / .xlsx / .doc | Office解析 | Phase 2G |
| 拡張子なし・不明 | ファイル復元 | Phase 2H |

---

### Phase 2A: 画像ステガノグラフィ
```bash
IMG="/workspace/<問題名>/<image>"

# Step 1: メタデータ詳細確認
docker exec ctf-forensics exiftool -a -u "$IMG"

# Step 2: binwalkで埋め込みファイル抽出
docker exec ctf-forensics binwalk -e "$IMG" --directory="$TARGET/output/binwalk"

# Step 3: foremost でファイル復元
docker exec ctf-forensics foremost -i "$IMG" -o "$TARGET/output/foremost"

# Step 4: LSBステガノグラフィ確認（PNG）
docker exec ctf-forensics zsteg "$IMG" 2>/dev/null | tee "$TARGET/output/zsteg.txt"

# Step 5: steghideでパスワードなし抽出
docker exec ctf-forensics steghide extract -sf "$IMG" -p "" -xf "$TARGET/output/steghide_out" 2>/dev/null

# Step 6: 色チャンネル・ビットプレーン解析
docker exec -i ctf-forensics python3 << 'PYTHON'
from PIL import Image
import numpy as np

img = Image.open("<image_path>")
arr = np.array(img)

# 各チャンネルのLSBを確認
for ch, name in enumerate(['R', 'G', 'B']):
    lsb = arr[:,:,ch] & 1
    # LSBを文字列として復元
    bits = lsb.flatten()
    chars = []
    for i in range(0, min(len(bits), 800), 8):
        byte = int(''.join(map(str, bits[i:i+8])), 2)
        if 32 <= byte <= 126:
            chars.append(chr(byte))
    result = ''.join(chars)
    if any(k in result.lower() for k in ['flag', 'ctf', 'key']):
        print(f"[+] {name}チャンネルLSBにフラグ候補: {result[:100]}")
    else:
        print(f"    {name}チャンネルLSB先頭: {result[:40]}")
PYTHON

# Step 7: 画像の差分・異常ピクセル確認
docker exec -i ctf-forensics python3 << 'PYTHON'
from PIL import Image

img = Image.open("<image_path>")
pixels = list(img.getdata())
# 端のピクセルや特定パターンを確認
print("画像サイズ:", img.size)
print("モード:", img.mode)
print("端のピクセル（最初の10個）:", pixels[:10])
PYTHON
```

---

### Phase 2B: 音声ステガノグラフィ
```bash
AUDIO="/workspace/<問題名>/<audio>"

# Step 1: メタデータ確認
docker exec ctf-forensics exiftool "$AUDIO"
docker exec ctf-forensics ffprobe "$AUDIO" 2>&1

# Step 2: スペクトログラム生成（視覚的にフラグが隠れているか確認）
docker exec -i ctf-forensics python3 << 'PYTHON'
import scipy.io.wavfile as wav
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

rate, data = wav.read("<audio_path>")
if len(data.shape) > 1:
    data = data[:,0]

plt.figure(figsize=(20, 5))
plt.specgram(data, Fs=rate, NFFT=1024, noverlap=512)
plt.colorbar()
plt.savefig("/workspace/<問題名>/output/spectrogram.png", dpi=150)
print("[+] スペクトログラム保存: output/spectrogram.png")
print("    → 画像を確認してフラグ文字が隠れていないか目視確認してください")
PYTHON

# Step 3: LSBステガノグラフィ（WAV）
docker exec -i ctf-forensics python3 << 'PYTHON'
import wave

with wave.open("<audio_path>", 'rb') as w:
    frames = bytearray(w.readframes(w.getnframes()))

# LSBを抽出
bits = [frame & 1 for frame in frames]
chars = []
for i in range(0, min(len(bits), 8000), 8):
    byte = int(''.join(map(str, bits[i:i+8])), 2)
    if 32 <= byte <= 126:
        chars.append(chr(byte))
result = ''.join(chars)
print("LSB抽出結果:", result[:200])
PYTHON

# Step 4: デュアルチャンネル確認（ステレオ音声）
docker exec -i ctf-forensics python3 << 'PYTHON'
import scipy.io.wavfile as wav
rate, data = wav.read("<audio_path>")
if len(data.shape) > 1:
    diff = data[:,0].astype(int) - data[:,1].astype(int)
    print("L-Rチャンネル差分の先頭:", diff[:20])
PYTHON
```

---

### Phase 2C: ネットワークキャプチャ解析（pcap）
```bash
PCAP="/workspace/<問題名>/<file>.pcap"

# Step 1: 基本統計
docker exec ctf-forensics tshark -r "$PCAP" -q -z io,stat,0 2>/dev/null
docker exec ctf-forensics tshark -r "$PCAP" -q -z conv,tcp 2>/dev/null | head -30

# Step 2: プロトコル一覧
docker exec ctf-forensics tshark -r "$PCAP" -q -z phs 2>/dev/null

# Step 3: フラグっぽい文字列を検索
docker exec ctf-forensics bash -c "tshark -r '$PCAP' -Y 'tcp or udp or http' \
    -T fields -e data.text 2>/dev/null | \
    grep -iE 'flag|ctf|key|secret' | head -20"

# Step 4: HTTPトラフィック抽出
docker exec ctf-forensics bash -c "tshark -r '$PCAP' -Y http -T fields \
    -e http.request.uri \
    -e http.file_data \
    2>/dev/null | head -50"

# Step 5: ファイル抽出（HTTPオブジェクト）
docker exec ctf-forensics mkdir -p "$TARGET/output/http_objects"
docker exec ctf-forensics tshark -r "$PCAP" --export-objects \
    http,"$TARGET/output/http_objects" 2>/dev/null
docker exec ctf-forensics ls "$TARGET/output/http_objects/"

# Step 6: DNS問い合わせ（DNSトンネリング確認）
docker exec ctf-forensics bash -c "tshark -r '$PCAP' -Y dns -T fields \
    -e dns.qry.name 2>/dev/null | sort -u | head -30"

# Step 7: FTP / SMB でファイル転送されていないか確認
docker exec ctf-forensics tshark -r "$PCAP" -Y ftp 2>/dev/null | head -20
docker exec ctf-forensics tshark -r "$PCAP" -Y smb 2>/dev/null | head -20

# Step 8: Pythonで詳細解析
docker exec -i ctf-forensics python3 << 'PYTHON'
from scapy.all import rdpcap, TCP, UDP, Raw, IP

packets = rdpcap("<pcap_path>")
print(f"総パケット数: {len(packets)}")

# Rawデータからフラグを探す
for i, pkt in enumerate(packets):
    if Raw in pkt:
        data = pkt[Raw].load
        try:
            text = data.decode('utf-8', errors='ignore')
            if any(k in text.lower() for k in ['flag', 'ctf{', 'key=']):
                print(f"[+] パケット {i}: {text[:200]}")
        except:
            pass
PYTHON
```

---

### Phase 2D: メモリダンプ解析
```bash
DUMP="/workspace/<問題名>/<file>.dmp"

# Step 1: OSプロファイルの特定
docker exec ctf-forensics python3 /opt/volatility3/vol.py \
    -f "$DUMP" windows.info 2>/dev/null || \
docker exec ctf-forensics python3 /opt/volatility3/vol.py \
    -f "$DUMP" linux.info 2>/dev/null

# Step 2: プロセス一覧
docker exec ctf-forensics python3 /opt/volatility3/vol.py \
    -f "$DUMP" windows.pslist 2>/dev/null | \
    tee "$TARGET/output/pslist.txt"

# Step 3: ネットワーク接続
docker exec ctf-forensics python3 /opt/volatility3/vol.py \
    -f "$DUMP" windows.netstat 2>/dev/null | \
    tee "$TARGET/output/netstat.txt"

# Step 4: 文字列検索
docker exec ctf-forensics bash -c "python3 /opt/volatility3/vol.py \
    -f '$DUMP' windows.strings \
    --strings-file <(strings '$DUMP' | grep -iE 'flag|ctf|key|password') \
    2>/dev/null | head -50"

# Step 5: ファイル・レジストリ抽出
docker exec ctf-forensics bash -c "python3 /opt/volatility3/vol.py \
    -f '$DUMP' windows.filescan 2>/dev/null | \
    grep -iE 'flag|secret|key|\.txt|\.zip|\.png'" | \
    tee "$TARGET/output/filescan.txt"

# Step 6: コマンド履歴
docker exec ctf-forensics python3 /opt/volatility3/vol.py \
    -f "$DUMP" windows.cmdline 2>/dev/null | \
    tee "$TARGET/output/cmdline.txt"

# Step 7: クリップボード内容
docker exec ctf-forensics python3 /opt/volatility3/vol.py \
    -f "$DUMP" windows.clipboard 2>/dev/null

# Step 8: 疑いのあるプロセスのダンプ
docker exec ctf-forensics python3 /opt/volatility3/vol.py \
    -f "$DUMP" windows.dumpfiles \
    --output-dir "$TARGET/output/dumpfiles" 2>/dev/null
```

---

### Phase 2E: ファイルシステム・ディスクイメージ解析
```bash
IMG="/workspace/<問題名>/<file>.img"

# Step 1: イメージ情報確認
docker exec ctf-forensics file "$IMG"
docker exec ctf-forensics fdisk -l "$IMG" 2>/dev/null

# Step 2: Sleuth Kitでファイルシステム確認
docker exec ctf-forensics mmls "$IMG" 2>/dev/null
docker exec ctf-forensics fsstat "$IMG" 2>/dev/null | head -30

# Step 3: ファイル一覧（削除済み含む）
docker exec ctf-forensics fls -r "$IMG" 2>/dev/null | tee "$TARGET/output/fls.txt"

# Step 4: 削除済みファイルの特定
docker exec ctf-forensics fls -r -d "$IMG" 2>/dev/null | \
    tee "$TARGET/output/deleted_files.txt"

# Step 5: 削除済みファイルを復元
docker exec ctf-forensics mkdir -p "$TARGET/output/recovered"
docker exec ctf-forensics bash -c "fls -r -d '$IMG' 2>/dev/null | awk '{print \$2}' | tr -d ':' | \
while read inode; do
    icat '$IMG' \"\$inode\" > '$TARGET/output/recovered/'\"\$inode\" 2>/dev/null
done"

# Step 6: foremost で全ファイル復元
docker exec ctf-forensics foremost -i "$IMG" -o "$TARGET/output/foremost" 2>/dev/null

# Step 7: マウントして確認
docker exec ctf-forensics bash -c "mkdir -p /tmp/mnt_ctf && \
    mount -o loop,ro '$IMG' /tmp/mnt_ctf 2>/dev/null && \
    find /tmp/mnt_ctf -type f | xargs grep -lE 'flag|ctf' 2>/dev/null; \
    umount /tmp/mnt_ctf 2>/dev/null"

# Step 8: 隠しファイル・隠しパーティション確認
docker exec ctf-forensics testdisk "$IMG" 2>/dev/null
```

---

### Phase 2F: PDF解析
```bash
PDF="/workspace/<問題名>/<file>.pdf"

# Step 1: メタデータ確認
docker exec ctf-forensics exiftool "$PDF"
docker exec ctf-forensics pdfinfo "$PDF" 2>/dev/null

# Step 2: テキスト抽出
docker exec ctf-forensics pdftotext "$PDF" "$TARGET/output/pdf_text.txt"
docker exec ctf-forensics bash -c "cat '$TARGET/output/pdf_text.txt' | \
    grep -iE 'flag|ctf|key|secret|password'"

# Step 3: 隠しテキスト・レイヤー確認（白文字など）
docker exec -i ctf-forensics python3 << 'PYTHON'
import fitz  # pymupdf

doc = fitz.open("<pdf_path>")
for page_num in range(len(doc)):
    page = doc[page_num]
    # 全テキストブロック（非表示含む）
    blocks = page.get_text("dict")["blocks"]
    for block in blocks:
        if "lines" in block:
            for line in block["lines"]:
                for span in line["spans"]:
                    text = span["text"].strip()
                    color = span.get("color", 0)
                    # 白色テキスト（隠しテキスト）
                    if color == 16777215 and text:
                        print(f"[+] 隠しテキスト発見 (p{page_num+1}): {text}")
                    if any(k in text.lower() for k in ['flag', 'ctf', 'key']):
                        print(f"[+] フラグ候補 (p{page_num+1}): {text}")
PYTHON

# Step 4: 埋め込みファイル・添付確認
docker exec -i ctf-forensics python3 << 'PYTHON'
import fitz

doc = fitz.open("<pdf_path>")
# 埋め込みファイル
for i in range(doc.embfile_count()):
    info = doc.embfile_info(i)
    data = doc.embfile_get(i)
    out = f"/workspace/<問題名>/output/embedded_{info['name']}"
    open(out, 'wb').write(data)
    print(f"[+] 埋め込みファイル抽出: {out}")
PYTHON

# Step 5: PDF構造解析（JavaScript・フォーム・暗号化確認）
docker exec ctf-forensics qpdf --check "$PDF" 2>&1
docker exec ctf-forensics bash -c "strings '$PDF' | grep -iE 'javascript|js|flag|key|encrypt'"

# Step 6: binwalkで隠しファイル
docker exec ctf-forensics binwalk -e "$PDF" --directory="$TARGET/output/binwalk_pdf"
```

---

### Phase 2G: Office（docx / pptx / xlsx）解析
```bash
OFFICE="/workspace/<問題名>/<file>"

# Step 1: メタデータ確認
docker exec ctf-forensics exiftool "$OFFICE"

# Step 2: Office形式はZIPなので展開して中身を確認
docker exec ctf-forensics bash -c "cp '$OFFICE' '$TARGET/output/office_copy.zip'"
docker exec ctf-forensics unzip -o "$TARGET/output/office_copy.zip" \
    -d "$TARGET/output/office_extracted" 2>/dev/null

# Step 3: 展開したXMLからフラグを検索
docker exec ctf-forensics bash -c "grep -r -iE 'flag|ctf|key|secret|password' \
    '$TARGET/output/office_extracted/' 2>/dev/null"

# Step 4: マクロ解析（マルウェア・隠しコード）
docker exec -i ctf-forensics python3 << 'PYTHON'
from oletools.olevba import VBA_Parser

vba = VBA_Parser("<office_path>")
if vba.detect_vba_macros():
    print("[+] VBAマクロ検出:")
    for (filename, stream_path, vba_filename, vba_code) in vba.extract_macros():
        print(f"  ファイル: {vba_filename}")
        print(vba_code[:500])
else:
    print("    VBAマクロなし")
PYTHON

# Step 5: 隠しシート・テキスト（Excel）
docker exec -i ctf-forensics python3 << 'PYTHON'
import openpyxl

try:
    wb = openpyxl.load_workbook("<office_path>")
    for sheet in wb.sheetnames:
        ws = wb[sheet]
        print(f"\nシート: {sheet} (state={ws.sheet_state})")
        for row in ws.iter_rows():
            for cell in row:
                if cell.value and isinstance(cell.value, str):
                    if any(k in cell.value.lower()
                           for k in ['flag', 'ctf', 'key', 'secret']):
                        print(f"  [+] セル{cell.coordinate}: {cell.value}")
except Exception as e:
    print(f"Excel解析エラー: {e}")
PYTHON

# Step 6: 隠し文字・コメント（Word）
docker exec -i ctf-forensics python3 << 'PYTHON'
from docx import Document

try:
    doc = Document("<office_path>")
    print("=== 本文テキスト ===")
    for para in doc.paragraphs:
        if para.text.strip():
            print(para.text[:200])

    print("\n=== コメント ===")
    for comment in doc.comments if hasattr(doc, 'comments') else []:
        print(comment.text)
except Exception as e:
    print(f"Word解析エラー: {e}")
PYTHON

# Step 7: 画像・埋め込みオブジェクト抽出
docker exec ctf-forensics bash -c "find '$TARGET/output/office_extracted' \
    -type f \( -name '*.png' -o -name '*.jpg' -o -name '*.emf' \) | \
while read f; do
    cp \"\$f\" '$TARGET/output/'
    echo \"[+] 画像抽出: \$(basename \$f)\"
done"
```

---

### Phase 2H: 不明ファイル・ファイル復元
```bash
FILE="/workspace/<問題名>/<file>"

# Step 1: マジックバイトで形式特定
docker exec ctf-forensics bash -c "xxd '$FILE' | head -4"
docker exec -i ctf-forensics python3 << 'PYTHON'
with open("<file_path>", 'rb') as f:
    header = f.read(16).hex()
print(f"ヘッダー: {header}")

# 主要なマジックバイト
signatures = {
    "ffd8ff": "JPEG",
    "89504e47": "PNG",
    "47494638": "GIF",
    "25504446": "PDF",
    "504b0304": "ZIP/Office",
    "7f454c46": "ELF",
    "4d5a": "PE/EXE",
    "1f8b": "GZIP",
    "52617221": "RAR",
    "377abcaf": "7ZIP",
}
for sig, name in signatures.items():
    if header.startswith(sig):
        print(f"[+] 形式: {name}")
PYTHON

# Step 2: foremost で全形式を対象に復元
docker exec ctf-forensics foremost -i "$FILE" -o "$TARGET/output/foremost_unknown"

# Step 3: binwalkで再帰的に展開
docker exec ctf-forensics binwalk -eM "$FILE" --directory="$TARGET/output/binwalk_deep"

# Step 4: Base64 / Hex エンコード確認
docker exec -i ctf-forensics python3 << 'PYTHON'
import base64, binascii

with open("<file_path>", 'rb') as f:
    data = f.read()

# Base64デコード試行
try:
    decoded = base64.b64decode(data)
    print(f"[+] Base64デコード成功: {decoded[:100]}")
except:
    pass

# XOR総当たり（1バイト鍵）
text = data[:200]
for key in range(256):
    xored = bytes(b ^ key for b in text)
    try:
        s = xored.decode('utf-8')
        if any(k in s.lower() for k in ['flag', 'ctf']):
            print(f"[+] XOR鍵 0x{key:02x}: {s[:100]}")
    except:
        pass
PYTHON
```

---

### Phase 3: フラグ抽出・報告
```bash
# 全出力からフラグ形式を一括検索
docker exec ctf-forensics bash -c 'grep -r -oiE "(flag|ctf|picoctf|diver[0-9]*)\{[^}]+\}" \
    "$TARGET/output/" 2>/dev/null | sort -u'

# 文字列全体からも検索
docker exec ctf-forensics bash -c "strings '$TARGET'/* 2>/dev/null | \
    grep -iE '(flag|ctf)\{[^}]+\}'"
```

---

### Phase 4: ナレッジ記録

フラグ取得後、**必ず** `/workspace/<問題名>/knowledge.md` を以下の形式で作成する。

```markdown
# <問題名> - Knowledge

## 問題概要
- カテゴリ: <画像ステガノ / 音声ステガノ / pcap / メモリダンプ / ディスク / PDF / Office / 不明>
- 難易度: <Easy / Medium / Hard>
- ファイル形式: <拡張子・形式>

## 特定した隠蔽手法・攻撃ベクタ
<どのような手法でデータが隠されていたか>

## 解法ステップ
1. <ステップ1>
2. <ステップ2>
3. ...

## 使用ツール・コマンド
- <ツール名>: <用途>

## フラグ
```
FLAG{...}
```

## 次回に活かせるポイント
<同種の問題への応用・注意点>
```

---

### Phase 5: コンテナ削除
knowledge.md を作成したら、必ずコンテナを削除する。

```bash
docker rm -f ctf-forensics
```

---

## 判断ルール

- コンテナ起動 → Phase 1〜3（自律的に進める） → Phase 4（knowledge.md作成） → Phase 5（コンテナ削除）の順を必ず守る
- Phase 1は必ず全項目実行してからカテゴリを判定する
- 複数カテゴリが疑われる場合はすべて並行して試す
- スペクトログラムなど視覚確認が必要なものはファイルを保存して人間に提示する
- 5回試みても解けない場合は収集した情報と仮説を詳細に報告する（この場合もknowledge.mdを作成してコンテナを削除する）
- メモリダンプはOSプロファイル特定に失敗した場合その旨を報告する

## 完了条件
以下をすべて満たしたら作業完了：
1. FLAG{...} / CTF{...} / picoCTF{...} 等の形式を取得
2. `/workspace/<問題名>/knowledge.md` を作成済み
3. `ctf-forensics` コンテナを削除済み

フラグ・使用した手法・knowledge.md のパスを報告すること。
