# Create a companion

A companion is a folder with two files:

```
my-companion/
  companion.json
  sheet.png
```

The folder's name is the companion's name: lowercase letters, digits and dashes.

## companion.json

```json
{
  "title": { "en": "My companion", "fr": "Mon compagnon" },
  "author": "Your name",
  "license": "CC-BY-4.0",
  "speed": { "working": 80, "idle": 300 }
}
```

`speed` is optional: milliseconds per frame, for each state.

## sheet.png

A PNG of **1088 x 440 pixels**: 8 frames of 136 x 88 in each of the 5 rows.

| Row | State | What it should say at a glance |
|---|---|---|
| 1 | working | Busy, fast, full of movement |
| 2 | waiting | Stopped, looking straight at you |
| 3 | done | A party |
| 4 | error | Something went wrong, and it is not moving |
| 5 | idle | Asleep, slow |

- Frame 8 is followed by frame 1: make it loop.
- Each pixel is fully opaque or fully transparent. Half-transparent pixels get an ugly edge on Windows.
- Keep a dark outline of one pixel: it stays readable on any wallpaper.
- Put the ground around row 82 of each frame, so that the companion sits at the bottom of the screen.
- Do not use the exact color `#ff00fe`: Windows makes it transparent.

Any pixel-art editor works. The built-in companions are drawn in Python: see `tools/draw/`.

## Try it

```
attelage companion add path/to/my-companion
attelage demo
```

## Share it

Open a pull request with your folder in `attelage/companions/`. It must be your own original character, released under CC BY 4.0; you are credited in its `companion.json`.
