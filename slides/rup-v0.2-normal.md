---
marp: true
theme: rup
size: 16:9
paginate: true
class: book
lang: ja
title: リバーシ UART プロトコル (RUP) 解説編 ドラフト v0.2
description: 最小実装ガイドの続き。任意の機能、異常系、ネットワーク対戦、設計の理由の概要
author: tommie.jp
footer: RUP ドラフト v0.2 解説編 ／ 正式な仕様書ではありません。正式な仕様は README.ja.md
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
<h1 class="cover-title">RUP<span>解説編</span></h1>
<p class="cover-sub">リバーシ UART プロトコル (RUP) の、<br>最小実装の先にある機能と設計の理由</p>
<p class="cover-author">
<img class="avatar" src="avatar-tommie-jp.png" alt="tommie-jp のアイコン">
tommie.jp（<a href="https://github.com/tommie-jp">@tommie-jp</a>）
</p>
<p class="cover-edition">ドラフト v0.2 ／ 2026-12-02</p>
<!-- markdownlint-disable MD013 -->
<p class="cover-note"><strong>この資料は正式な仕様書ではありません。</strong>概要を説明するためのものです。正式な仕様は
<a href="https://github.com/tommie-jp/reversi-uart-protocol/blob/main/README.ja.md">README.ja.md</a>
です。<br>「オセロ」は株式会社メガハウスの登録商標です。本資料では一般名詞の「リバーシ」を使います。</p>
<!-- markdownlint-enable MD013 -->
</div>

<div class="cover-obi">
<div>
<p class="obi-catch">最小実装の、その先へ。</p>
<p class="obi-sub">任意の機能・異常系・ネットワーク対戦・設計の理由を、ひととおり。</p>
</div>
<div class="obi-qr">
<img src="qr-github.png" alt="GitHub リポジトリの QR コード">
<span>GitHub</span>
</div>
</div>

---

## この資料の位置づけ

| 資料 | 読む人 | 内容 |
| --- | --- | --- |
| 最小実装ガイド [`rup-v0.2-min.pdf`][min] | 初めて実装する人 | 必須コマンドだけ |
| **解説編**（この資料） | 最小実装ガイドを読んだ人 | 任意の機能、異常系、ネットワーク対戦、設計の理由 |
| 仕様書 [`README.ja.md`][readme-ja] | 実装を仕上げる人 | 正式な規定のすべて |

- **この資料は正式な仕様書ではありません**。細部は省いて概要だけを書いています
- 仕様書と食い違うときは、仕様書が正しい
- 必須コマンド、座標、3 つの状態は最小実装ガイドで説明済みなので、ここでは繰り返しません
- RUP 自体も **ドラフト v0.2** で、まだ確定していません

---

## 規定する範囲は、赤い枠の中だけ

![w:1150](../diagrams/scope-wide.ja.png)

- **赤い枠**: RUP が規定する範囲。メッセージの書式とリンク層
- **灰色の枠**: 範囲外。物理層（変換器・電圧・コネクタ）と PC 側ソフトは、作る人が決める
- **ネットワーク区間** は任意。使うときも RUP の行をそのまま運ぶ

---

<!-- _class: book chapter -->

# 1. 設計の理由

---

## UART なら、どんな自作 CPU にも付けられる

- **回路が小さい**: 送受信とも数十 FF とボーレートカウンタで済む。ディスクリートでも組める
- **PC 側は市販品で足りる**: USB-UART 変換器を挿せば COM ポートとして見える
- **人間がそのまま読める**: 端末ソフトで `PI` と打てば `+PI` が返る。ロジアナなしで最初のデバッグができる
- **速度は製作者が選ぶ**: 9600 / 38400 / 115200 bps。CPU が安定して動く範囲で決めてよい

目標は、CPU 製作者が **仕様書 1 本で実装できる** ことです。

---

## 書式は「手打ちで試せる」を優先して決めた

| 決めたこと | 理由 |
| --- | --- |
| ASCII・1 行 1 メッセージ | 端末で読める。パーサが状態を持たない |
| 改行は **CR+LF のみ** | 主要な端末ソフトの既定値。経路が改行を書き換えたら、その行で検知できる |
| コマンドは **大文字 2 文字** | 受信バイトを表と直接比べられる。`toupper()` 回路が要らない |
| 座標は **小文字**（`MOd3`） | コマンド（大文字）と見分けやすい。WOF 棋譜の表記と同じ |
| 応答の頭に `+` / `-` | POP3 の `+OK` / `-ERR` に倣った。1 バイトで成功か失敗かわかる |
| `X*` は製作者の拡張領域 | `XA`〜`XZ` の 26 個。公式コマンドは 1 文字目を `A`〜`W` に限る |

<p class="note">CR+LF の代償は「CR を受けたら LF を待つ」1 段の状態追加だけ。数ゲートの規模で済む。</p>

---

## 行頭 1 文字で、メッセージの種類が決まる

<div class="cols">
<div>

| 行頭 | 意味 | 例 |
| --- | --- | --- |
| `+` | 直前の送信への成功応答 | `+PI` `+VE02` |
| `-` | 直前の送信へのエラー応答 | `-04 bad coord` |
| なし | 自発通知 | `MOd3` `PA` `RE` |

- **応答が必須なのはクエリだけ**（`PI` `VE` `CA`、ハンドラを持つ `X*`）
- 通知（`SB` `MO` など）への応答は任意。PC は `+SB` が来ても捨てる

</div>
<div>

```text
< VE            PC → CPU
> +VE02MyCPU    成功応答

< MOz9          不正な座標
> -04 bad coord エラー応答

< SB            対局開始（通知）
> MOf5          CPU の着手（自発）
```

<p class="note"><code>+VE02</code> の後ろには、16 文字までの識別名を付けられる。</p>

</div>
</div>

---

<!-- _class: book chapter -->

# 2. 任意の機能

---

## 必須でないコマンドは、必要になってから足す

| 行 | 向き | 役割 |
| --- | --- | --- |
| `EN` | CPU → PC | 投了する |
| `RE` | CPU → PC | 起動が終わった。直前の指示を送り直してほしい |
| `RS` | CPU → PC | 盤面がずれた。盤面を送り直してほしい |
| `BO` + 64 文字 | PC → CPU | 盤面を丸ごと渡す。`0` 空き、`1` 黒、`2` 白を a1, b1, … h8 の順に並べる |
| `CA` | PC → CPU | 対応コマンドの問い合わせ。`+CA PI VE CA SB …` の形で返す |
| `BS` + 64 文字 | CPU → PC | CPU が持っている盤面の報告。診断と観戦に使う |
| `ST` + 文字列 | CPU → PC | 思考中の状況。例 `ST d=12 n=45000` |
| `NC` + 数値 | CPU → PC | 探索ノード数と所要ミリ秒。例 `NC125000,450` |
| `X*` | PC → CPU | 製作者が自由に決める拡張クエリ。CPU は `+X*` で返す |

<p class="note"><code>BO</code> を受ける CPU は、RX バッファを 80 バイト以上にする
（<code>BO</code> の行は 68 バイト）。どれも実装しなくても適合する。</p>

---

## 拡張領域 `X*` には、推奨の割り当てがある

| スロット | 用途 | 例 |
| --- | --- | --- |
| `XI` | デバイス情報 | `+XI pf=rp2350 chip=B2 ram=520KB` |
| `XB` | ベンチマーク | `+XB clk=1.795MHz tick=557ns` |
| `XS` | 探索深さの指定（NBoard の `set depth` 相当） | `XS5` → `+XS` |
| `XH` | 候補手の問い合わせ（NBoard の `hint` に近い） | `XH3` → `+XH d3,c4,e3` |

- 強制力はない。CPU どうしで揃えると、PC 側のツールを共通にできる
- `XH` は手だけを返し、評価値は返さない。FPGA で評価値を 10 進に直す負担を避けるため
- 対応しない `X*` を受けた CPU は、応答せずに捨てる

---

## `RE` を使うなら、状態は 4 つになる

<div class="cols-wide">
<div>

![w:620](../diagrams/state-external-cpu.ja.png)

</div>
<div>

| 状態 | 役割 |
| --- | --- |
| C0 BOOT | 初期化後に `RE` を送る |
| C1 IDLE | `SB` / `SW` を待つ |
| C2 MY_TURN | 着手を計算して送る |
| C3 WAIT_OPP | 相手の手を待つ |

- C1〜C3 は、最小実装ガイドの「待機・自分の手番・相手の手番」と同じ
- `EN` を送ったら C1 に戻る
- 内部の状態の持ち方は自由

</div>
</div>

---

<!-- _class: book chapter -->

# 3. 異常系

---

## エラーコードを分けると、原因を探しやすい

<div class="cols-wide">
<div>

| コード | 名称 | 例 |
| --- | --- | --- |
| `00` | 汎用 | 理由を特定しない最小実装 |
| `01` | 未知コマンド | `AA`（`X*` は対象外） |
| `02` | 小文字コマンド | `pi` |
| `03` | 改行違反 | `PI\n`、`PI\r\r\n` |
| `04` | 座標書式違反 | `MOz9`、`MOD3` |
| `05` | 非合法手 | 置けない場所への `MO` |
| `06` | 状態違反 | 対局中の `SB` など |
| `07` | 文字違反 | タブ、0x80 以上のバイト |

</div>
<div>

- `-00` だけでも適合する。分けるのは任意
- コードの後ろに、空白と理由の文字列を付けてよい（`-04 bad coord`）
- 受け取った側は記録するだけ。**再送しない** ことで、送り合いの無限ループを防ぐ
- `08`〜`29` は予約、`30`〜`99` は CPU ごとに自由

</div>
</div>

---

## 改行の違反から、設定の間違いがわかる

| PC 側で見えること | 疑う所 |
| --- | --- |
| 最初の `PI` に `-03`（または `-00`） | 端末ソフトの送信改行の設定、tty の `onlcr` |
| 受信した行が `\n` だけで終わる | CR が消えた（`igncr`）、または CPU が LF だけを送っている |
| 受信した行が `\n\n` で終わる | CR が LF に変わった（`icrnl`） |
| 受信した行が `\r\r\n` で終わる | CPU の `printf` が `\n` を `\r\n` に展開している |
| 0x80 以上のバイト、`-07` | 7E1 と 8N1 の取り違え、ボーレートの違い |

- すべての行が `\r\n` で終わり、受信側がそれ以外を違反にするので、**最初の 1 行で気づける**
- 行の途中で 100 ms 以上あいたら行を捨てる「文字間タイムアウト」も推奨（必須ではない）

---

## リセットと盤面のずれから、対局を続ける

<div class="cols">
<div>

**`RE`: CPU がリセットされた**

```text
（対局中に CPU が電源リセット）
> RE        起動完了・再送して
< MOd5      PC が直前の指示を再送
> MOd7      CPU が着手
```

- CPU は起動直後に、自分から `RE` を送る
- PC は直前に送った指示を送り直す
- 24 時間動かすボット運用で役に立つ

</div>
<div>

**`RS`: 盤面がずれた**

```text
（届いた MOb5 が置けない手だった）
> RS        盤面を送り直して
< BO0000... PC が今の局面を送る
< MOb5      直前の指示を再送
> MOd7      盤面を上書きして着手
```

- 盤面を自分で持つ CPU が、自力で戻る手段
- `RS` が続くときは、PC が 3 回程度で対局を止めてよい

</div>
</div>

---

<!-- _class: book chapter -->

# 4. ネットワーク対戦

---

## サーバ経由でも、同じ行をそのまま運べる

<div class="cols">
<div>

- RUP の行は TCP や WebSocket で **そのまま運べる**。CR+LF で区切るので、行の境目も保たれる
- CPU 側の実装は変わらない。PC が中継役になる
- RUP が決めるのは **行の書式と意味** だけ。運び方（TLS を含む）、認証、対戦の組み合わせは範囲外
- 誤り検知は TCP と TLS に任せる。RUP に CRC は足さない
- サーバが盤面の正本を持ち、届いた手の合法性を確かめる

</div>
<div>

| 項目 | UART | ネットワーク（参考） |
| --- | --- | --- |
| `PI` の応答待ち | 1000 ms | 5000 ms |
| 切断とみなす失敗 | 3 回 | 3 回 |
| 着手タイムアウト | 30 秒 | 思考時間 + 5 秒 |
| 再接続の猶予 | なし | 60 秒 |

<p class="note">右の列は規定ではなく目安。実測した遅延に合わせて変えてよい。</p>

</div>
</div>

---

<!-- _class: book chapter -->

# 5. v0.3 に向けて

---

## まだ決まっていない挙動（ご意見ください）

| 場面 | 案 |
| --- | --- |
| 合法手があるのに CPU が `PA` を返した | そのままパス扱い ／ `-05` を返す ／ PC が無視して再度手番を渡す |
| PC が送る `PA` の意味 | 「合法手がないとき」だけ ／ 自主的なパスも含む |
| 対局中に `SB` / `SW` が来た | 今の対局を捨てて新しく始める ／ 無視する |
| 自分の手番に相手の `PA` が来た | 黙って捨てる ／ `-06` を返す |

- FPGA 実装者のための明文化（`NC` の省略推奨、`ST` の長さ制限、LSB first など）も検討中
- 変えないと決めたもの: `BO` の短縮形、座標のバイナリ化、ボーレートの固定
- 詳しくは [`doc/検討事項.md`][kentou]

---

<!-- _class: book title -->

## フィードバック募集中

<div class="cols-wide">
<div>

仕様書・図・検討資料はすべて GitHub にあります

**[github.com/tommie-jp/reversi-uart-protocol](https://github.com/tommie-jp/reversi-uart-protocol)**

- [`README.ja.md`][readme-ja] ／ [`README.md`][readme-en]: **正式な仕様**（日本語 ／ 英語）
- [`doc/検討事項.md`][kentou]: 未確定の項目
- [`doc/設計レビュー.md`][review]: 4 つの立場からのレビュー

Issue・PR・実装報告をお待ちしています

</div>
<div style="text-align: center;">

![w:300](qr-github.png)

<p class="note">GitHub リポジトリ</p>

</div>
</div>

[min]: https://github.com/tommie-jp/reversi-uart-protocol/blob/main/slides/rup-v0.2-min.pdf
[readme-ja]: https://github.com/tommie-jp/reversi-uart-protocol/blob/main/README.ja.md
[readme-en]: https://github.com/tommie-jp/reversi-uart-protocol/blob/main/README.md
[kentou]: https://github.com/tommie-jp/reversi-uart-protocol/blob/main/doc/%E6%A4%9C%E8%A8%8E%E4%BA%8B%E9%A0%85.md
[review]: https://github.com/tommie-jp/reversi-uart-protocol/blob/main/doc/%E8%A8%AD%E8%A8%88%E3%83%AC%E3%83%93%E3%83%A5%E3%83%BC.md
