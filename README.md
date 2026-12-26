# The Rolling-Pin Getaway Cart

[![make.fun bounty](https://make.fun/badge/u-luna-dev-hamster-vs-croissant-the-wordless-rescue-38275c2f.svg)](https://make.fun/bounty/u-luna-dev-hamster-vs-croissant-the-wordless-rescue-38275c2f)
[![rank](https://make.fun/badge/u-luna-dev-hamster-vs-croissant-the-wordless-rescue-38275c2f/fynix39/hamster-croissant-getaway-cart/rank.svg)](https://make.fun/bounty/u-luna-dev-hamster-vs-croissant-the-wordless-rescue-38275c2f)
[![reward](https://make.fun/badge/u-luna-dev-hamster-vs-croissant-the-wordless-rescue-38275c2f/fynix39/hamster-croissant-getaway-cart/reward.svg)](https://make.fun/bounty/u-luna-dev-hamster-vs-croissant-the-wordless-rescue-38275c2f)

A wordless kitchen-counter rescue, drawn entirely by a
standard-library-only Python program — no image model, no PIL, no assets.

The twist: the tiny hamster is not dragging the giant croissant bare-pawed.
He has rigged it onto a getaway cart — a wooden plank on two cracker
wheels with a rolling-pin axle — and hauls it by a tow rope, cheeks
stuffed, teeth gritted, sweat flying, away from its empty plate. Flour
paw prints trail across the counter, and a cat watches from behind the
flour jar, saying nothing.

## Run

```sh
python3 main.py            # writes $MAKEFUN_OUTPUT_DIR/entry.png (default /output)
```

The program renders at 2x with its own scanline rasterizer (ellipses,
polygons, capsules, arcs), box-downsamples for anti-aliasing, and encodes
the 1024x1024 PNG by hand with `zlib`. Output is deterministic:
byte-identical on every run, mode 0644, well under 1 MiB. No text appears
anywhere in the picture.
