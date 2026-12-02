# RUP conformance test vectors

[English](README.md) | [日本語](README.ja.md)

Test data for checking whether a CPU conforms to the
[Reversi UART Protocol specification, draft v0.2](../README.md). The vectors are
plain JSON that pairs "bytes to send" with "expected responses". They depend on
no programming language and no test framework.

- File: [vectors-v02.json](vectors-v02.json) (43 cases: 41 required,
  2 recommended)
- Status: **draft**. Like the specification, nothing here is final. Feedback
  is welcome
- Section numbers (§) refer to [README.md](../README.md)

> This folder holds data only. The program that runs the vectors (the runner) is
> not included; it will live in a separate repository. For the background, see
> [docs/対応ツール検討.md](../docs/対応ツール検討.md) (Japanese).

## Example

```json
{
  "id": "eol-lf-only",
  "ref": "5.2",
  "level": "required",
  "title": {
    "en": "LF without a preceding CR: exactly one error line, then the parser recovers",
    "ja": "LF の直前が CR でない。エラーを 1 回だけ返し、次の行から復帰する"
  },
  "steps": [
    {"send": "PI\n"},
    {"expect_error": "03"},
    {"silence_ms": 300},
    {"send": "PI\r\n"},
    {"expect": "^\\+PI$"}
  ]
}
```

This is the conformance check of §5.2. It sends a line that ends with a lone LF,
checks that exactly one error line comes back, and then checks that `PI` is
answered with `+PI`.

## File format

### Top level

| Key | Meaning |
| ---- | ---- |
| `format` | Version of this format. Currently `1` |
| `rup` | Specification version the vectors target. The same two digits as `<NN>` in `+VE<NN>` |
| `defaults.timeout_ms` | How long `expect` and `expect_error` wait for a line (1000 ms, the `PI` response time of §6) |
| `ignore` | Regular expressions for lines to skip in every case (see "Skipped lines" below) |
| `before_each` | Steps to run before each case. They return the CPU to IDLE |
| `cases` | The test cases |

### Case (an element of `cases`)

| Key | Required | Meaning |
| ---- | ---- | ---- |
| `id` | ✔ | Name of the case. Unique within the file |
| `ref` | ✔ | Section of the specification the case is based on (for example `5.2`, `7.2 #10`) |
| `level` | ✔ | `required` (a failure is a violation) / `recommended` (a failure is an unimplemented recommendation) |
| `title` | ✔ | Human-readable description, in `en` and `ja` |
| `steps` | ✔ | Steps, run in order |
| `requires_ca` | | Run the case only if the `+CA` response lists all of these mnemonics. Otherwise skip it |
| `unless_ca` | | Skip the case if the `+CA` response lists any of these mnemonics |
| `ignore` | | Additional regular expressions for lines to skip during this case only |

### Step (an element of `steps`)

| Step | Meaning |
| ---- | ---- |
| `{"send": "..."}` | Send these bytes in one write, with no gaps (see the note in §5.2) |
| `{"pause_ms": N}` | Send nothing for N ms |
| `{"expect": "regex"}` | The next line received must match the regular expression. An optional `"timeout_ms"` changes how long to wait |
| `{"expect_error": "NN"}` | The next line received must be an error response `-<NN>[ <reason>]` (§7.2 #14) |
| `{"silence_ms": N}` | No line may arrive for N ms |
| `{"drain_ms": N}` | Discard whatever arrives until N ms pass with no bytes. Not used for the verdict |

## Rules for runners

A runner must follow these rules.

1. **One character is one byte**: characters U+0000 to U+00FF in a `send` string
   are sent as bytes of the same value (Latin-1). Byte 0x80 is written as `"\u0080"`.
2. **Line splitting**: bytes received from the CPU are split into lines by the
   rules of §5.2. If a line does not end with CR+LF, or contains a byte that may
   not be used (§5), the case fails. Regular expressions are applied to the line
   with the trailing CR+LF removed.
3. **Regular expressions**: only syntax that means the same in Python and
   JavaScript is used (`^` `$` `|` `( )` `[ ]` `{m,n}` `?` `*` `+` `.` and
   escapes such as `\+`).
4. **Skipped lines**: a line that matches any `ignore` expression is treated as
   if it had not arrived. This applies to `expect`, `expect_error` and
   `silence_ms` alike. The top-level `ignore` covers the notifications a CPU may
   send at will (`ST`, `NC`, `BS`) and the optional acknowledgements of
   notifications (`+SB` and so on, §7.2 #13).
5. **`expect_error`**: the step passes if the line matches
   `^-[0-9]{2}( [ -~]{0,64})?$`. In addition, if the code is neither the given
   `NN` nor `00`, report it as an **unimplemented recommendation** (§7.3: "use
   the most specific code that applies"; the `-00` of a minimal implementation
   passes).
6. **Reading `+CA`**: first send `CA` and collect the set of mnemonics in the
   response. `requires_ca` and `unless_ca` are evaluated against this set. If no
   `+CA` is received, treat the set as empty.
7. **Independent cases**: run `before_each` before every case. It sends `ED` to
   return the CPU to IDLE and discards the response. An `ED` received in IDLE is
   discarded (§12), so this is harmless.
8. **Verdict**: a case fails if any step does not hold. Report a failed
   `required` case as a **violation of the specification**, and a failed
   `recommended` case as an **unimplemented recommendation**.

## Assumptions

- **The CPU has booted and is in IDLE**: if the CPU resets during a case and
  `RE` arrives, the case fails.
- **Moves are awaited for 30 seconds**: every `expect` that waits for a move
  carries `"timeout_ms": 30000` (the default move timeout of §6).
- **`timeout-inter-character` is for a direct UART connection only**: a network
  in between cannot keep the 100 ms spacing (§6).
- **Cases that load a position need `BO`**: they are skipped for a CPU whose
  `+CA` does not list `BO`.

## Cases

| `id` prefix | Count | What is checked | Section |
| ---- | ---- | ---- | ---- |
| `query-` | 4 | Responses to `PI`, `VE`, `CA` and their format. Queries sent in one burst | §7, §11 |
| `empty-` | 2 | Empty lines are dropped silently | §5.1 |
| `eol-` | 4 | The four line-ending violations, and recovery afterwards | §5.2 |
| `char-` | 5 | Bytes that may not be used (TAB, NUL, DEL, 0x80, 0xFF) | §5 |
| `cmd-` | 4 | Lowercase commands, unknown commands | §5.1 |
| `x-` | 3 | An `X*` with no handler is dropped silently. Responses to `XI`, `XB` | §7.1 #12 |
| `idle-` | 3 | `MO`, `PA`, `EB` received in IDLE are discarded | §12 |
| `game-` | 5 | First move, reply, queries during a game, end of game, `BO` not accepted during a game | §7.1, §11, §12 |
| `coord-` | 6 | Coordinate format violations, and the game continuing afterwards | §8 |
| `move-` | 1 | Response to an illegal move (recommended) | §7.3 |
| `timeout-` | 1 | Inter-character timeout (recommended) | §6 |
| `bo-` | 5 | A 68-byte line, moves from a position loaded with `BO`, passing | §7.1 #5, §8 |

## Not covered by the vectors

The following cannot be written as vectors, because what to send depends on the
CPU's responses, or because they need an action outside the UART. A runner
implements them as code.

- Every move the CPU plays through a whole game is legal
- The `RE` flow (recovery from a reset) and the `RS` flow (recovery from a
  board mismatch) (§13)
- `+CA` lists all the mandatory commands

The following are not checked because the specification leaves them open.

- `SB` / `SW` received during a game, and `PA` received on the CPU's own turn
  (the `※` cells of §12)
- Lines with extra characters after a command (`PIX`, `MOd33` and the like)
- A malformed `BO` (not 64 characters, or characters other than `0` to `2`)

## How the vectors were checked

The vectors were run against model CPUs written to follow the specification
(2026-12-02).

| Model CPU | Result |
| ---- | ---- |
| Full implementation (`-01` to `-07`, `BO`, `XI`, inter-character timeout, optional acknowledgements and notifications) | 42 cases pass, 1 skipped (no `XB`) |
| Minimal implementation (every error is `-00`, no `BO`, no inter-character timeout) | 36 cases pass, 6 skipped, 1 unimplemented recommendation |
| Deliberately non-conforming implementations (echoes input / accepts a lone LF / does not check move legality) | Each one fails |

They have not yet been run against a real CPU.

## License

[CC BY 4.0](../LICENSE), the same as the specification.
