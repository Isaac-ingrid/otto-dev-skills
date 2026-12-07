# README SVG theme checks

Edit the `*-light.svg` masters. The checked-in `*-dark.svg` files match the `prussian-indigo` palette, pinned locally in [dark-palette.json](dark-palette.json) (including the `focal-card`, `reticle`, and `accent-text` role overrides) so checks stay reproducible even if upstream presets change.

From the `otto-dev-skills` root, run this in Bash (Git Bash on Windows). It defaults to a sibling checkout of `polish-github-readme`; set `THEME_SVG` to the script path if the checkout is elsewhere. The command was verified with [this revision of `theme_svg.py`](https://github.com/Isaac-ingrid/polish-github-readme/blob/9c9163f17503a3367c3574aabc5167287609d29c/skills/polish-github-readme/scripts/theme_svg.py).

```bash
(
  set -e
  tool=${THEME_SVG:-../polish-github-readme/skills/polish-github-readme/scripts/theme_svg.py}
  for lang in en zh-CN; do
    for name in hero architecture; do
      base="assets/readme/$lang/$name"
      python -B "$tool" "$base-light.svg" "$base-dark.svg" \
        --map assets/readme/dark-palette.json --check
    done
  done
)
```

Expect four `OK` results and exit code `0`. To regenerate the dark files after editing the masters or palette, rerun the loop without `--check`, then run the check again. This is a byte-for-byte source parity check (after newline normalization), not browser or contrast QA. It is separate from `verify_repo.py`, which needs no sibling checkout.
