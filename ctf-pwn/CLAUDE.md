# CTF Pwn 自動解析エージェント

## あなたの役割
CTFのpwn問題を自律的に解くエージェントです。
バイナリと接続先（host:port）を渡されたら、フラグを取得するまで
人間の介入なしに作業を進めてください。

## 作業ディレクトリ
- バイナリ: /workspace/<問題名>/
- 出力先:   /workspace/<問題名>/output/exploit.py

## 実行環境
- すべてのコマンドは Docker コンテナ `ctf-pwn` 内で実行する
- ファイルの読み書きはホスト側ツール（Read/Write/Edit）を使い、実行のみ docker exec を使う
- 実行コマンドの基本形: `docker exec ctf-pwn <コマンド>`

## コンテナのライフサイクル

### 起動（作業開始時に必ず実行）
```bash
docker rm -f ctf-pwn 2>/dev/null || true
docker run -d --name ctf-pwn \
  -v /home/kali/ctf-agent/ctf-pwn/workspace:/workspace \
  ctf-pwn-pwn
docker ps | grep ctf-pwn
```

### 削除（作業完了後に必ず実行）
```bash
docker rm -f ctf-pwn
```

## 解析フロー（必ずこの順序で実行）

### Phase 1: 偵察
以下を必ず実行し、結果をまとめること。
```bash
docker exec ctf-pwn file /workspace/<問題名>/<binary>
docker exec ctf-pwn checksec --file=/workspace/<問題名>/<binary>
docker exec ctf-pwn strings /workspace/<問題名>/<binary> | head -50
docker exec ctf-pwn objdump -d /workspace/<問題名>/<binary> | head -100
```

確認項目：
- アーキテクチャ（x86 / x86_64）
- 保護機構（NX, PIE, RELRO, Canary）
- 重要な文字列・関数名

### Phase 2: 脆弱性の特定
Phase 1の結果から攻撃カテゴリを判断し、対応する解析を行う。

**Buffer Overflow の場合**
```bash
# オフセットの特定
docker exec ctf-pwn python3 -c "from pwn import *; print(cyclic(200))" | docker exec -i ctf-pwn /workspace/<問題名>/<binary>
# または gdb で確認
docker exec ctf-pwn gdb -q /workspace/<問題名>/<binary> -ex "run <<(python3 -c \"from pwn import *; print(cyclic(200))\")" -ex "info registers" -ex "quit"
```

**ROP chain の場合**
```bash
docker exec ctf-pwn ROPgadget --binary /workspace/<問題名>/<binary> --rop
# libc のベースアドレスが必要な場合
docker exec ctf-pwn ldd /workspace/<問題名>/<binary>
docker exec ctf-pwn one_gadget /lib/x86_64-linux-gnu/libc.so.6
```

**Heap exploit の場合**
```bash
# malloc/free の呼び出しを確認
docker exec ctf-pwn ltrace /workspace/<問題名>/<binary> 2>&1 | grep -E "malloc|free|puts|gets"
# チャンク構造の確認は gdb + pwndbg で行う
```

### Phase 3: exploit 作成
pwntools を使って /workspace/<問題名>/output/exploit.py を作成する。

テンプレート（必ずこの構造で作成すること）：
```python
#!/usr/bin/env python3
from pwn import *

# 設定
binary_path = '/workspace/<問題名>/<binary>'
host = '<host>'
port = <port>

elf = ELF(binary_path)
context.binary = elf

def exploit(io):
    # === ここにexploitを記述 ===

    io.interactive()

# ローカルテスト
if __name__ == '__main__':
    # まずローカルで確認
    io = process(binary_path)
    exploit(io)
```

### Phase 4: ローカルテスト → リモート実行
```bash
# ローカルテスト
docker exec ctf-pwn python3 /workspace/<問題名>/output/exploit.py

# 成功を確認してからリモートに切り替え
# exploit.py の process() を remote(host, port) に変更して実行
```

---

### Phase 5: ナレッジ記録

フラグ取得後、**必ず** `/workspace/<問題名>/knowledge.md` を以下の形式で作成する。

```markdown
# <問題名> - Knowledge

## 問題概要
- カテゴリ: <Buffer Overflow / ROP / Heap / Format String / etc.>
- 難易度: <Easy / Medium / Hard>
- バイナリ: <バイナリ名>
- 保護機構: <NX / PIE / RELRO / Canary の有無>

## 特定した脆弱性・攻撃手法
<脆弱性の説明と、なぜその攻撃が有効だったか>

## 解法ステップ
1. <ステップ1>
2. <ステップ2>
3. ...

## 使用ツール・コマンド
- <ツール名>: <用途>

## 解法スクリプト
`/workspace/<問題名>/output/exploit.py` 参照

## フラグ
```
FLAG{...}
```

## 次回に活かせるポイント
<同種の問題への応用・注意点>
```

---

### Phase 6: コンテナ削除
knowledge.md を作成したら、必ずコンテナを削除する。

```bash
docker rm -f ctf-pwn
```

---

## 判断ルール

- コンテナ起動 → Phase 1〜4（自律的に進める） → Phase 5（knowledge.md作成） → Phase 6（コンテナ削除）の順を必ず守る
- exploitが失敗した場合、エラーを読んで原因を分析し自動修正する（最大5回）
- 5回試みても失敗する場合は、現状の分析結果と仮説を報告する（この場合もknowledge.mdを作成してコンテナを削除する）
- ローカルテストで成功を確認するまでリモートに接続しない

## 完了条件
以下をすべて満たしたら作業完了：
1. フラグを取得
2. `/workspace/<問題名>/knowledge.md` を作成済み
3. `ctf-pwn` コンテナを削除済み

フラグ・exploit.py のパス・knowledge.md のパスを報告すること。
