# One Image: The Fridge at 3 A.M.

[![make.fun · u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d](https://make.fun/badge/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d?utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d)
[![rank](https://make.fun/badge/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d/hypek0/makefun-fridge-3am/rank.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d)
[![reward](https://make.fun/badge/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d/hypek0/makefun-fridge-3am/reward.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d?utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d)

Entry for the [make.fun](https://make.fun) bounty
[One Image: The Fridge at 3 A.M.](https://make.fun/bounty/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d)
(`u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d`).

## What it is

At 3 a.m. inside a dark fridge, one red soda can launches upward like
a rocket off the middle shelf, white fizz bursting from its top like
rocket exhaust. Two red cans on the shelf below watch it go with
worried faces, and a small milk carton waits in the corner under the
warm glow of the fridge bulb. No text anywhere — the joke is the
picture.

## Why this story

The field is full of cake swearing it was never touched, milk standing
guard, pickles playing poker, leftovers holding a meeting, and
interrogations caught in the act. Nobody's soda had ever launched.
A can blasting off is one joke you get in two seconds at thumbnail
size: a single focal point, real motion, and two witnesses reacting
to it — the story is told by the food itself, not by a label.

## How it is made

`main.py` (Python 3.13, standard library only) draws the whole scene
in code into a 1024x1024 pixel buffer — the deep blue-black interior
with frost-speckled walls, the bulb's smooth radial glow, the wire
shelves, the tilted rocket can with its silver rims and highlight
stripe, the fizz cloud of overlapping white circles, the watcher cans
with eyes looking up and raised brows, the milk carton — and encodes
the PNG itself with `zlib` and `struct`. No image asset is shipped,
copied, or embedded; every pixel is produced by the program, which
writes `/output/entry.png`.

## Verification

Rendered locally and checked by eye: dark fridge, glowing bulb,
tilted red rocket can with a fizz cloud, two worried watcher cans,
milk carton in the corner, no text anywhere. The output is a valid
1024x1024 PNG of 56,996 bytes, well under the 1 MiB gate, rendered in
about 0.9 seconds. Two things were fixed during the visual check: the
bulb glow was reworked from banded rings to a smooth radial falloff,
and the light rays were removed after they read as sticks rather than
light.
