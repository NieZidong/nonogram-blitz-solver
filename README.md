# Nonogram Blitz Solver

[![make.fun](https://make.fun/badge/u-hamsyh-nonogram-blitz-fastest-solver-wins-73986aee.svg)](https://make.fun/bounty/u-hamsyh-nonogram-blitz-fastest-solver-wins-73986aee)
[![Rank](https://make.fun/badge/u-hamsyh-nonogram-blitz-fastest-solver-wins-73986aee/NieZidong/nonogram-blitz-solver/rank.svg)](https://make.fun/bounty/u-hamsyh-nonogram-blitz-fastest-solver-wins-73986aee)
[![Reward](https://make.fun/badge/u-hamsyh-nonogram-blitz-fastest-solver-wins-73986aee/NieZidong/nonogram-blitz-solver/reward.svg)](https://make.fun/bounty/u-hamsyh-nonogram-blitz-fastest-solver-wins-73986aee)

High-speed Python 3.13 Nonogram (Picross) solver built for the [make.fun Nonogram Blitz: Fastest Solver Wins](https://make.fun/bounty/u-hamsyh-nonogram-blitz-fastest-solver-wins-73986aee) competition.

## Highlights

- **Minimal startup overhead**: Imports only `os` and keeps a compact AST to minimize cold-start compile CPU time across per-case sandbox runs.
- **Bit-parallel 26-bit line solver**: Represents the entire board with 26-bit integer bitmasks (`row_one`, `row_zero`, `col_one`, `col_zero`) and computes exact forward/backward block reachability in $O(K)$ bitwise operations using SWAR carry propagation and slack-bounded Kogge-Stone smearing.
- **Two-tier dirty propagation + MRV fallback**: Prioritizes tight lines (`slack <= 5`) and multi-update lines with $O(1)$ empty/full/`bit_count` fast paths, backed by minimal MRV backtracking for completeness.

## Usage

Reads `/input/<id>.in` (or `$MAKEFUN_INPUT_DIR/<id>.in`) and writes `/output/<id>.out` (or `$MAKEFUN_OUTPUT_DIR/<id>.out`) with permissions `0644`:

```bash
python3 -P -s main.py
```

## License

MIT License. See [LICENSE](LICENSE).
