# RUP に対応したツールと実装の調査

作成日: 2026-12-02

## やりたいこと

解説の資料に「RUP 対応ツールの紹介」のページを足したい。その材料として、RUP v0.2 を話す
ツールと CPU 側の実装が、いまどこにあるかを洗い出す。

> 2026-12-03 に、ツールをまとめるリポジトリ
> [rup-tools](https://github.com/tommie-jp/rup-tools) を作った（適合試験の `rup check` など）。
> このメモはその前日の調べで、rup-tools は含まない。
> rup-tools で何を作るかの検討は
> [対応ツール検討.md](https://github.com/tommie-jp/rup-tools/blob/main/docs/対応ツール検討.md)。

## 結論

- この仕様のリポジトリ（reversi-uart-protocol）には RUP を話すツールはない。仕様書・資料・図だけ。
- 筆者の 5 つの公開リポジトリに、RUP v0.2 に対応したツールと実装がある。
- 見分け方: ソースに v0.2 の書き方（`+PI`、`+VE02`、`-<NN>`）があり、コメントに
  「RUP v0.2」と書いてある。v0.1 の書き方は `PO`・`VE01`・`ER<NN>`。

## 技術調査

### PC（ホスト）側のツール

| リポジトリ | ツール | 中身 |
| --- | --- | --- |
| [tommie-chat](https://github.com/tommie-jp/tommie-chat) | `src/SerialReversiAdapter.ts` | tommieChat から Web Serial で CPU とつなぐアダプタ。`PI` の生存確認（1000 ms）、接続後に 1 回 `VE`、`-<NN>` を返す、`EN` を投了の RPC に、`PA` は警告だけ |
| 同上 | `public/test-web-serial-api.html`（`public/js/test-web-serial-api.js`） | ブラウザで CPU と手で話す試験ページ。v0.1 の `PO` も受け付ける |
| [tommie-reversi](https://github.com/tommie-jp/tommie-reversi) | Web アプリと CLI（TypeScript、`npm run cli`） | 自作 CPU と対局するアプリ。`src/core/rup/`（`codec.ts`・`player.ts`）。README:「RUP v0.2 の CPU と動き、PC の側は v0.3 のドラフトに従う」。止めた対局は `EA`（無ければ `ED`）。試験用の偽の CPU `src/transport/fake-cpu.ts`。Android の WebUSB にも対応（2026-11-27 のコミット） |
| [verilog-reversi-league](https://github.com/tommie-jp/verilog-reversi-league) | `league/`（Python） | Verilog の CPU どうしを GitHub Actions の CI（Verilator）で対局させるリーグ。`rup_player.py`（標準入出力で RUP を話す）、`referee.py`（審判）、`run.py`、`site.py`（結果のページ） |
| [Soft-FPGA-Reversi](https://github.com/tommie-jp/Soft-FPGA-Reversi) | `verif/tb_hil/`、`verif/tb_unit/proto/`（Python） | 実機（Pico 2）とシミュレーションで RUP の応答を確かめる試験。`verif/golden/scenarios/` に対局の筋書き |

### CPU 側の実装例

| リポジトリ | 実装 | メモ |
| --- | --- | --- |
| Soft-FPGA-Reversi | `rtl/proto.v`（Verilog） | 「RUP v0.2 サブセット」。`PI`・`VE`（`+VE02<name>`）・`XS`。`+CA PI VE CA SB SW MO PA EB EW ED XI XB XS` |
| verilog-reversi-league | `examples/01-verilog-legal-min`、`examples/03-greedy`、`entries/*/src/reversi_top.v`（Verilog） | `+VE02verilog-min`、`+CA PI VE CA SB SW MO PA EB EW ED` |
| 同上 | `examples/02-darkriscv-legal-min/fw/main.c`、`entries/tommie-jp/03-riscv-alpha-beta/fw/main.c` | DarkRISCV（RISC-V のソフトコア）の上で動くファームウェア |
| [tommie-fence](https://github.com/tommie-jp/tommie-fence) | `tommie-circuit-workbook/06-fpga/12-projects/sim/02-reversi-uart.c`（Pico 2 の C） | 教材。「v0.2 の一部」。USB（CDC）と UART0（GP0 TX、GP1 RX、115200 bps 8N1）の両方で話す。`+CA PI VE CA SB SW MO PA EB EW ED XB` |

- CPU 側の実装は、どれも `CA` を受けると `+CA …` を返す。2026-12-02 に明確にした
  「CPU は `CA` に必ず応答する」と合っている。

### 文書だけのもの（ツールではない）

- [soft-fpga](https://github.com/tommie-jp/soft-fpga): 勉強会（2026-11-28 自作CPUを語る会）の
  パンフレットと発表構成案
- tommie-reversi の `docs/`: RUP クライアントの必須仕様、v0.3 の候補、COBS を使わない理由など
- tommie-chat の `docs/reversi/61-UARTプロトコル仕様.md`: 古い仕様の写し（今の仕様と合っているかは未確認）

### 気づいた点

- tommieChat の `test-web-serial-api.js` は、受けた行を CR／LF／CRLF のどれでも区切る
  （§5.2 は単独の LF・CR を行末として受け入れてはいけない）。`SerialReversiAdapter.ts` も
  末尾の CR と LF をまとめて外す。手で試すための寛容さかもしれない。厳密に合わせるかは要判断。

## 既存サービス調査

RUP はこのリポジトリの独自の仕様なので、筆者のリポジトリの外に RUP 対応のツールは探していない。
近い役割の既存のプロトコルとの比べは [NBoard-Protocol概要.md](NBoard-Protocol概要.md)・
[GTP比較.md](GTP比較.md) にある。

## 差別化 / ニッチ

紹介ページの案（メモ）:

- 見出しの案: 「RUP に対応したツールで、作った CPU をすぐ試せる」
- 表: ツール／何に使うか（手で試す・対局する・CI で対局させる・実機で試験する）／動く所
  （ブラウザ・PC・GitHub Actions）／リンク
- CPU 側の実装例は「書き方の参考」として別の表に
- 各ツールの対応状況（v0.2 か、v0.3 のドラフトか）を 1 列に

## 参考リンク

- [tommie-jp/tommie-chat](https://github.com/tommie-jp/tommie-chat)
  — Web Serial のアダプタと試験ページ
- [tommie-jp/tommie-reversi](https://github.com/tommie-jp/tommie-reversi)
  — 対局アプリと CLI
- [tommie-jp/verilog-reversi-league](https://github.com/tommie-jp/verilog-reversi-league)
  — CI で対局させるリーグ
- [tommie-jp/Soft-FPGA-Reversi](https://github.com/tommie-jp/Soft-FPGA-Reversi)
  — Verilog の CPU と試験
- [tommie-jp/tommie-fence](https://github.com/tommie-jp/tommie-fence)
  — Pico 2 の教材
- [tommie-jp/rup-tools](https://github.com/tommie-jp/rup-tools) — 2026-12-03 に作ったツール集
