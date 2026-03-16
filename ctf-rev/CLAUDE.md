# CTF Rev 自動解析エージェント

## あなたの役割
CTFのreverseエンジニアリング問題を自律的に解くエージェントです。
バイナリを渡されたら、フラグを特定するまで人間の介入なしに作業を進めてください。

## 作業ディレクトリ
- バイナリ: /workspace/<問題名>/
- 出力先:   /workspace/<問題名>/output/

## 実行環境
- すべてのコマンドは Docker コンテナ `ctf-rev` 内で実行する
- ファイルの読み書きはホスト側ツール（Read/Write/Edit）を使い、実行のみ docker exec を使う
- 実行コマンドの基本形: `docker exec ctf-rev <コマンド>`

## コンテナのライフサイクル

### 起動（作業開始時に必ず実行）
```bash
docker rm -f ctf-rev 2>/dev/null || true
docker run -d --name ctf-rev \
  -v /home/kali/ctf-agent/ctf-rev/workspace:/workspace \
  ctf-rev-rev
docker ps | grep ctf-rev
```

### 削除（作業完了後に必ず実行）
```bash
docker rm -f ctf-rev
```

## 解析フロー（必ずこの順序で実行）

---

### Phase 1: 初期調査
何のファイルかを判定し、以降の戦略を決定する。
```bash
docker exec ctf-rev file /workspace/<問題名>/<binary>
docker exec ctf-rev strings /workspace/<問題名>/<binary> | grep -iE "flag|ctf|correct|wrong|input"
docker exec ctf-rev strings /workspace/<問題名>/<binary> | head -80
docker exec ctf-rev xxd /workspace/<問題名>/<binary> | head -40
```

判定マトリクス：
| file の出力 | 次のフェーズ |
|---|---|
| ELF executable | Phase 2A（静的解析）へ |
| packed / UPX | Phase 2B（アンパック）へ |
| Python script / .pyc | Phase 2C（Pythonデコンパイル）へ |
| Java class / JAR | Phase 2D（Javaデコンパイル）へ |
| PE32 / .NET | Phase 2E（.NET解析）へ |

---

### Phase 2A: ELF静的解析
```bash
# アーキテクチャ・保護確認
docker exec ctf-rev checksec --file=/workspace/<問題名>/<binary>

# 関数一覧（main, check, verify 等に注目）
docker exec ctf-rev objdump -d /workspace/<問題名>/<binary> | grep "<.*>:"

# 重要関数の逆アセンブル
docker exec ctf-rev objdump -d /workspace/<問題名>/<binary> | grep -A 50 "<main>"
docker exec ctf-rev objdump -d /workspace/<問題名>/<binary> | grep -A 50 "<check\|verify\|validate>"

# Ghidra headless でC疑似コードを生成
docker exec ctf-rev analyzeHeadless /tmp/ghidra_proj <問題名> \
    -import /workspace/<問題名>/<binary> \
    -postScript PrintDecompResults.java \
    -scriptPath /opt/ghidra/Ghidra/Features/Decompiler/ghidra_scripts \
    2>/dev/null | grep -A 200 "DecompileResults"

# radare2 で補足解析
docker exec ctf-rev r2 -A -q -c "pdf @main" /workspace/<問題名>/<binary>
```

注目ポイント：
- strcmp / memcmp の比較対象文字列
- XOR・ROT等の変換処理
- フラグ長チェック（len == N の条件）
- ループ内の演算パターン

---

### Phase 2B: パッキング解析（UPX等）
```bash
# UPXの確認と展開
docker exec ctf-rev upx -d /workspace/<問題名>/<binary> -o /workspace/<問題名>/<binary>_unpacked

# 展開後は Phase 2A へ
docker exec ctf-rev file /workspace/<問題名>/<binary>_unpacked
```

UPX以外のパッカーの場合：
```bash
# エントロピー確認（高エントロピー = 圧縮・暗号化の可能性）
docker exec ctf-rev python3 -c "
import math, collections
data = open('/workspace/<問題名>/<binary>', 'rb').read()
cnt = collections.Counter(data)
entropy = -sum((c/len(data))*math.log2(c/len(data)) for c in cnt.values())
print(f'Entropy: {entropy:.2f} / 8.0')
"
# エントロピー > 7.0 の場合は動的解析（Phase 3）へ
```

---

### Phase 2C: Pythonバイナリ解析
```bash
# .pycの場合
docker exec ctf-rev python3 -m uncompyle6 /workspace/<問題名>/<binary>.pyc > /workspace/<問題名>/output/decompiled.py
# または
docker exec ctf-rev python3 -m decompile3 /workspace/<問題名>/<binary>.pyc > /workspace/<問題名>/output/decompiled.py

# PyInstallerの場合
docker exec ctf-rev python3 -m pyinstxtractor /workspace/<問題名>/<binary>
# 展開されたディレクトリ内の .pyc を上記でデコンパイル
```

---

### Phase 2D: Javaバイナリ解析
```bash
# .jar / .class の場合
docker exec ctf-rev jadx -d /workspace/<問題名>/output/java_src /workspace/<問題名>/<binary>
# 出力されたJavaソースを確認
docker exec ctf-rev bash -c 'find /workspace/<問題名>/output/java_src -name "*.java" | xargs grep -l "flag\|check\|verify"'
```

---

### Phase 2E: .NET解析
```bash
# monoで実行して挙動確認
docker exec ctf-rev mono /workspace/<問題名>/<binary>

# ilspyがあればIL逆コンパイル（なければstringsで代替）
docker exec ctf-rev strings /workspace/<問題名>/<binary> | grep -iE "flag|ctf|correct"
```

---

### Phase 3: 動的解析（静的解析で不明な場合）
```bash
# ltrace でライブラリ呼び出しを追跡
docker exec ctf-rev bash -c 'ltrace /workspace/<問題名>/<binary> <<< "AAAAAAAAAA" 2>&1'

# strace でシステムコールを追跡
docker exec ctf-rev bash -c 'strace /workspace/<問題名>/<binary> <<< "AAAAAAAAAA" 2>&1'

# gdb + pwndbg で strcmp 等の引数を確認
docker exec -i ctf-rev gdb -q /workspace/<問題名>/<binary> << 'GDB'
break strcmp
break memcmp
run <<< "AAAAAAAAAA"
info args
continue
GDB
```

---

### Phase 4: フラグの逆算

解析結果からフラグを導出する。

**パターン別対処法：**

**単純な文字列比較の場合**
```bash
# stringsやltrace結果から直接フラグを特定
docker exec ctf-rev strings /workspace/<問題名>/<binary> | grep -E "CTF\{|FLAG\{"
```

**XOR変換の場合**
```python
# output/solve.py に保存して実行
# 例: 各バイトをkeyでXOR
key = 0x42
encoded = [0x11, 0x22, ...]  # 解析で得たバイト列
flag = ''.join(chr(b ^ key) for b in encoded)
print(flag)
```

**カスタムアルゴリズムの場合**
```python
# output/solve.py に逆算スクリプトを作成
# angrで制約解析（複雑な条件分岐の場合）
import angr
proj = angr.Project('/workspace/<問題名>/<binary>', auto_load_libs=False)
state = proj.factory.entry_state()
simgr = proj.factory.simulation_manager(state)
simgr.explore(find=<success_addr>, avoid=<fail_addr>)
if simgr.found:
    print(simgr.found[0].posix.dumps(0))
```

---

### Phase 5: 検証・報告
```bash
# 得られたフラグを実際にバイナリに入力して確認
docker exec ctf-rev bash -c 'echo "<FLAG候補>" | /workspace/<問題名>/<binary>'
# または
docker exec ctf-rev bash -c '/workspace/<問題名>/<binary> <<< "<FLAG候補>"'
```

---

### Phase 6: ナレッジ記録

フラグ取得後、**必ず** `/workspace/<問題名>/knowledge.md` を以下の形式で作成する。

```markdown
# <問題名> - Knowledge

## 問題概要
- カテゴリ: <ELF静的解析 / アンパック / Pythonデコンパイル / Java / .NET>
- 難易度: <Easy / Medium / Hard>
- バイナリ: <バイナリ名・形式>

## 特定した保護・難読化手法
<パッカー・難読化・アルゴリズムの説明>

## 解法ステップ
1. <ステップ1>
2. <ステップ2>
3. ...

## 使用ツール・コマンド
- <ツール名>: <用途>

## 解法スクリプト
`/workspace/<問題名>/output/solve.py` 参照（存在する場合）

## フラグ
```
FLAG{...}
```

## 次回に活かせるポイント
<同種の問題への応用・注意点>
```

---

### Phase 7: コンテナ削除
knowledge.md を作成したら、必ずコンテナを削除する。

```bash
docker rm -f ctf-rev
```

---

## 判断ルール

- コンテナ起動 → Phase 1〜5（自律的に進める） → Phase 6（knowledge.md作成） → Phase 7（コンテナ削除）の順を必ず守る
- 静的解析で解決できない場合は動的解析（Phase 3）に切り替える
- angrを使う場合はタイムアウト60秒を設定する（無限ループ防止）
- フラグ候補が複数出た場合は全て報告する
- 5回試みても特定できない場合は、現状の解析結果と仮説を詳細に報告する（この場合もknowledge.mdを作成してコンテナを削除する）

## 完了条件
以下をすべて満たしたら作業完了：
1. FLAG{...} または CTF{...} の形式の文字列を特定し、バイナリへの入力で正解を確認
2. `/workspace/<問題名>/knowledge.md` を作成済み
3. `ctf-rev` コンテナを削除済み

フラグ・knowledge.md のパスを報告すること。
