---
marp: true
theme: rup
size: 16:9
paginate: true
class: book
lang: ja
title: リバーシ UART プロトコル (RUP) 最小実装ガイド ドラフト v0.2
description: 自作 CPU を RUP に対応させるために、最初に実装する必須コマンドだけをまとめた資料
author: tommie.jp
footer: RUP ドラフト v0.2 最小実装ガイド ／ 正式な仕様は README.ja.md
---

<!-- markdownlint-disable MD025 MD033 -->
<!-- _class: cover -->
<!-- _paginate: false -->
<!-- _footer: "" -->

<div class="cover-art">
<img src="../doc/images/social-preview.ja.png" alt="自作 CPU と PC を UART でつなぐ図">
</div>

<div class="cover-text">
<p class="cover-label">REVERSI UART PROTOCOL</p>
<h1 class="cover-title">RUP<span>最小実装ガイド</span></h1>
<p class="cover-sub">自作 CPU に、はじめて実装する人へ</p>
<p class="cover-author">
<img class="avatar" src="avatar-tommie-jp.png" alt="tommie-jp のアイコン">
tommie.jp（<a href="https://github.com/tommie-jp">@tommie-jp</a>）
</p>
<p class="cover-edition">ドラフト v0.2 ／ 2026-12-02</p>
<!-- markdownlint-disable MD013 -->
<p class="cover-note">この資料は必須コマンドだけを説明します。正式な仕様は
<a href="https://github.com/tommie-jp/reversi-uart-protocol/blob/main/README.ja.md">README.ja.md</a>
です。<br>「オセロ」は株式会社メガハウスの登録商標です。本資料では一般名詞の「リバーシ」を使います。</p>
<!-- markdownlint-enable MD013 -->
</div>

<div class="cover-obi">
<div>
<p class="obi-catch">読み終えたら、RTL を書きはじめられる。</p>
<p class="obi-sub">受信 9 種・送信 5 種・状態 3 つ。最小実装に要ることだけを集めました。</p>
</div>
<div class="obi-qr">
<img src="qr-github.png" alt="GitHub リポジトリの QR コード">
<span>GitHub</span>
</div>
</div>

---

## 作るもの: PC と UART で対局する CPU

![w:1100](../diagrams/test-setup.ja.png)

- PC の対局プログラムが **相手の手** を送り、CPU が **自分の手** を返す
- RUP が決めるのは、UART を流れる **文字の並び** だけ。変換器・電圧・コネクタは自由
- 端末ソフトから手で打っても同じように動く。最初の動作確認はこれでできる

---

## UART の設定と、1 行の形

<style scoped>table td:first-child { white-space: nowrap; }</style>

<div class="cols-wide">
<div>

| 項目 | 値 |
| --- | --- |
| ボーレート | 自分で選ぶ（9600 / 38400 / 115200 bps など）。PC が合わせる |
| フレーム | 8N1（8 ビット、パリティなし、ストップ 1 ビット） |
| フロー制御 | なし |
| 文字 | ASCII |
| 行末 | `\r\n`（0x0D 0x0A）だけ |
| 送信と受信 | 独立して動かす（全二重） |

</div>
<div>

**1 行が 1 メッセージ**。先頭の大文字 2 文字がコマンド。

```text
M    O    d    3    \r   \n
0x4D 0x4F 0x64 0x33 0x0D 0x0A
```

- コマンドは **大文字**、座標は **小文字**
- 文字の間に空白は入れない
- 受けた文字を **送り返さない**（エコーしない）

</div>
</div>

---

## 実装するコマンドは、これで全部

<div class="cols">
<div>

**受け取る行**（PC → CPU、9 種）

| 行 | 意味 |
| --- | --- |
| `SB` | 対局開始。あなたは黒（先手） |
| `SW` | 対局開始。あなたは白（後手） |
| `MOd3` | 相手が d3 に置いた |
| `PA` | 相手がパスした |
| `EB` `EW` `ED` | 終局（黒勝ち・白勝ち・引き分け） |
| `PI` | 動いているか。`+PI` を返す |
| `VE` | バージョンは何か。`+VE02` を返す |

</div>
<div>

**送る行**（CPU → PC、5 種）

| 行 | いつ送るか |
| --- | --- |
| `MOd3` | 自分の手番に、d3 へ置く |
| `PA` | 自分の手番に、置ける所がない |
| `+PI` | `PI` を受けたらすぐ |
| `+VE02` | `VE` を受けたらすぐ |
| `-00` | エラーになる行を受けたとき |

- どの行も末尾に `\r\n` が付く
- `SB` `MO` などに返事は要らない
- 受け取る行は最長 6 バイト（`MOd3\r\n`）

</div>
</div>

---

## 座標は a1 が左上。盤面は CPU が自分で持つ

<div class="cols">
<div>

<table class="board">
<tr><th></th><th>a</th><th>b</th><th>c</th><th>d</th><th>e</th><th>f</th><th>g</th><th>h</th></tr>
<tr><th>1</th><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td></tr>
<tr><th>2</th><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td></tr>
<tr><th>3</th><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td></tr>
<tr><th>4</th><td></td><td></td><td></td><td class="w">白</td><td class="b">黒</td><td></td><td></td><td></td></tr>
<tr><th>5</th><td></td><td></td><td></td><td class="b">黒</td><td class="w">白</td>
<td class="m">f5</td><td></td><td></td></tr>
<tr><th>6</th><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td></tr>
<tr><th>7</th><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td></tr>
<tr><th>8</th><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td></tr>
</table>

<p class="note" style="text-align: center;">初期局面。黄色のマスが <code>MOf5</code> の位置</p>

<!-- markdownlint-disable MD013 -->
<p class="note">ルール:
<a href="https://www.megahouse.co.jp/othello/what/">オセロ公式サイト「オセロってなに？」</a>（日本語）<br>
<a href="https://www.worldothello.org/about/about-othello/othello-rules/official-rules/english">世界オセロ連盟 Official Rules</a>（英語）</p>
<!-- markdownlint-enable MD013 -->

</div>
<div>

- **列** は `a`〜`h`（左から右）、**行** は `1`〜`8`（上から下）。`MO` の後ろは列、行の順
- 列の番号 = 文字 − `'a'`、行の番号 = 文字 − `'1'`。`f5` なら

  ```text
  列の番号 = 'f'(0x66) - 'a'(0x61) = 5
  行の番号 = '5'(0x35) - '1'(0x31) = 4
  ```

- `SB` か `SW` を受けたら、盤面を **初期局面** にする。**黒が先手**
- 盤面の持ち方（配列、ビットボードなど）は自由

</div>
</div>

---

## 状態は 3 つで足りる

<div class="cols-wide">
<div>

| 状態 | 起きること | 次の状態 |
| --- | --- | --- |
| **待機** | `SB` を受ける | 自分の手番 |
| | `SW` を受ける | 相手の手番 |
| **自分の手番** | 手を決めて `MO` を送る | 相手の手番 |
| | 置ける所がなく `PA` を送る | 相手の手番 |
| **相手の手番** | `MO` を受けて盤面を更新する | 自分の手番 |
| | `PA` を受ける | 自分の手番 |
| 対局中の 2 つ | `EB` `EW` `ED` を受ける | 待機 |

- 電源を入れたら **待機** から始める
- `PI` と `VE` には、**どの状態でも** すぐ返す。状態は変えない

</div>
<div>

![w:440](../diagrams/minimal-impl.ja.png)

<p class="note">回路の構成例。思考ロジックと UART の間に、行パーサと状態機械を置く。</p>

</div>
</div>

---

## 対局の流れ

<div class="cols">
<div>

<div class="flow-box">
<div class="legend">

凡例:
`<` は PC → CPU を意味する
`>` は CPU → PC を意味する（`\r\n` は省略）

</div>

```text
< PI        動いているか
> +PI
< VE        バージョンは何か
> +VE02     02 は RUP のバージョンを示す
< SB        対局開始。CPU は黒
> MOf5      CPU の手
< MOd6      相手の手
> MOc3      CPU の手
  ...       交互に続く
< PI        対局の途中にも来る
> +PI
< PA        相手がパス
> MOh8      CPU がもう 1 手
  ...
< EB        終局。黒の勝ち
```

</div>

</div>
<div>

- **最初に送るのは PC**。CPU は受けた行に応じるだけで、電源を入れる順番を気にしなくてよい
- `PI` は ping。**1 秒以内** に `+PI` を返す。手を考えている間も返す
- 3 回続けて返さないと、PC は切断とみなす
- 手は **30 秒以内** を目安に返す（PC 側の既定値）
- 終局は PC が判定して `EB` `EW` `ED` で知らせる。CPU は待機に戻る

</div>
</div>

---

## 行の受け方

<div class="cols-narrow">
<div>

1. 1 バイトずつ受ける
2. 1・2 バイト目でコマンドを決める
3. `MO` なら 3・4 バイト目を列と行として読む
4. `\r` の次に `\n` が来たら、その行を実行する

行を丸ごとためるバッファは要りません。数バイト分のレジスタと小さな状態機械で作れます。

**送信中も受信を止めない**。`+VE02` を送っている間に次の行が届くことがあります。

</div>
<div>

| 受けたバイト列 | 判定 | 理由 | 対応 |
| --- | --- | --- | --- |
| `PI\r\n` | 正常 | 正しい行 | `+PI` を返す |
| `\r\n` | 正常 | 空行 | 何もしない |
| `PI\n` | エラー | `\r` がない | `-00` を返す |
| `PI\r\r\n` | エラー | `\r` の次が `\n` でない | `-00` を返す |
| `pi\r\n` | エラー | 小文字 | `-00` を返す |
| `MOD3\r\n` | エラー | 座標が大文字 | `-00` を返す |
| `MOz9\r\n` | エラー | 盤の外 | `-00` を返す |

<p class="note"><code>\r</code> だけ、<code>\n</code> だけを行末として受け入れてはいけません。
端末ソフトの設定違いに、最初の 1 行で気づくための決まりです。</p>

</div>
</div>

---

## エラーには `-00` を返し、次の行から続ける

| 受けたもの | すること |
| --- | --- |
| 知らないコマンド、小文字のコマンド、`\r\n` でない行末、a〜h・1〜8 でない座標、ASCII の印字可能文字でないバイト | `-00\r\n` を **1 回** 返す |
| 空行（`\r\n` だけ） | 何も返さず捨てる |
| `X` で始まる行、`BO` で始まる行 | 何も返さず捨てる（任意の機能。[解説編][normal]で説明） |
| 今の状態に合わない行（待機中の `MO` など） | 何も返さず捨てる |

- どの場合も **次の `\n` まで読み飛ばし**、その次の行から普通に受ける
- 回路は「直前が `\r` だった」「読み飛ばし中」の **フラグ 2 つ** で足りる
- `-00` を受けた PC は記録するだけで、同じ行を送り直さない

---

## 端末ソフトから手で試す

<style scoped>h3 { margin: 0 0 8px; } p { margin: 0 0 10px; }</style>

<div class="cols-narrow">
<div>

### 1. つなぐ

<div class="conn">
<div class="box cpu">自作 CPU<span class="port">UART</span></div>
<div class="link">↔</div>
<div class="box bridge">USB-UART<br>変換器</div>
<div class="link">↔</div>
<div class="box pc"><span class="port">USB</span>PC<span class="sub">端末ソフト</span></div>
</div>

- CPU の TX を変換器の RX へ、CPU の RX を変換器の TX へつなぐ。GND も共通にする
- 変換器の電圧（3.3 V か 5 V）を CPU の I/O に合わせる
- PC では変換器が COM ポート（Linux は `/dev/ttyUSB0` など）として見える

</div>
<div>

### 2. 打つ

送信改行を **CR+LF** にして、上から順に打つ

| 打つ行 | 返ってくる行 |
| --- | --- |
| `PI` | `+PI`。`-00` が返るときは、端末ソフトが LF だけを送っている |
| `VE` | `+VE02` |
| `pi` | `-00`（小文字なのでエラー） |
| `PI` | `+PI`。エラーの次の行から普通に受けている |
| `SB` | `MOf5` など、黒の初手 |
| `MOd6` など、白の合法手 | CPU の次の手 |
| `EB` | 返事なし。待機に戻る |

</div>
</div>

---

## ここまでで RUP v0.2 に適合します

<div class="cols-wide">
<div>

次に読むもの

- **解説編** [`rup-v0.2-normal.pdf`][normal]: エラーコード、リセットからの復帰、拡張コマンド、ネットワーク対戦、設計の理由
- **仕様書** [`README.ja.md`][readme-ja]: 正式な規定。この資料と食い違うときは仕様書が正しい

どちらも GitHub にあります。

**[github.com/tommie-jp/reversi-uart-protocol](https://github.com/tommie-jp/reversi-uart-protocol)**

</div>
<div style="text-align: center;">

![w:260](qr-github.png)

<p class="note">GitHub リポジトリ</p>

</div>
</div>

[normal]: https://github.com/tommie-jp/reversi-uart-protocol/blob/main/slides/rup-v0.2-normal.pdf
[readme-ja]: https://github.com/tommie-jp/reversi-uart-protocol/blob/main/README.ja.md
