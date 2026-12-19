# AlgoPapa Animations

Source code for the animations in the [AlgoPapa](https://www.youtube.com/@AlgoPapa) YouTube channel: algorithms explained by *showing* them, for people with zero programming background.

Everything is animated with [ManimCE](https://www.manim.community/).

## Videos

| Video | Code | Watch |
|---|---|---|
| Merge Sort | [`01.merge-sort/`](01.merge-sort/) | [Watch](https://youtu.be/WCllWuVDb8I) |

Each video has its own folder containing:

- `animation.py`: the Manim script for the video, plus any assets it uses
- Plain Python implementations of the algorithms covered in the video, with no Manim involved (e.g. `merge_sort.py` is just merge sort). Read or run these if you only want the algorithm itself.

## Requirements

- Python 3.10+
- ManimCE: `pip install manim` (see the [installation guide](https://docs.manim.community/en/stable/installation.html) for system dependencies like FFmpeg)
- Some scenes use the **Consolas** font, which ships with Windows. On other systems, swap it for any monospace font you have.

Assets like images are included in each video's folder.

## Rendering

From inside a video's folder:

```bash
# quick preview (480p, 15fps)
manim -ql animation.py <SceneName>

# final quality (1080p, 30fps)
manim -qh --frame_rate 30 animation.py <SceneName>
```

Most videos are split into sections, each one a method called from `construct`. Comment out the ones you don't need to render only part of a video.

## Credits

- Music in the videos: Vincent Rubinetti, [*The Music of 3Blue1Brown*](https://vincerubinetti.bandcamp.com/album/the-music-of-3blue1brown). Used with permission, not included in this repo.
- Built with [Manim Community Edition](https://www.manim.community/)
