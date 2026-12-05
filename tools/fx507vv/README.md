# FX507VV: 30 FPS test plan

Target: i7-13620H, RTX 4060 Laptop (8 GB VRAM), 16 GB system RAM. Count real frames; switch off frame generation. This branch does not yet claim 30 FPS.

## Comparing main with this branch

1. Build both revisions using the repository's normal Windows build process. Use your own game files; don't commit game content or logs containing personal paths.
2. Use the same Windows/NVIDIA versions, plugged-in laptop power mode, in-game save, display mode and settings. Start with the Series S/Fast profile, medium textures and ray tracing off. Keep the viewport resolution and all upscaling settings identical.
3. Let shader preload finish on each revision. Record cold preload duration and peak committed memory separately; the first engine change targets that phase, not steady-state FPS.
4. On each revision, record at least 125 seconds of the same busy driving route, three times, after a warm-up. Exclude menus and loading screens. Capture from the game process and the same swap chain, with no FPS cap for the initial comparison.
5. Save a frame-time CSV with one row per frame. Use `MsBetweenPresents` or `frame_ms`, or name the milliseconds column explicitly:
   ```text
   py -3 tools/fx507vv/frame_pacing.py capture.csv
   py -3 tools/fx507vv/frame_pacing.py capture.csv --column YourMillisecondsColumn
   ```
6. If all three runs meet the pacing target and there are no crashes, repeat with a 30 FPS cap to check the actual capped experience. Record the three result lines, minimum available physical RAM, peak committed memory, peak dedicated GPU memory, and any crash/stutter notes. Share only the summary unless more detail is needed.

The pacing check requires at least 120 seconds of frames, effective FPS at least 29.5 (rounding allowance for 30), p95 at most 35 ms, p99 at most 50 ms, and no frames over 100 ms. A result below that is useful: it tells us whether to work on frame throughput, intermittent stalls, or memory pressure. Don't count generated frames.

## What changed

The Windows preload entry point defaults to two workers when installed RAM is at most 20 GiB. Explicit `--jobs` or `LEILA_PRELOAD_JOBS` still wins. This applies to shader translation, pipeline warm-up and pipeline library generation during preload. It does not change the in-game frame cap, texture budget or allocator defaults.

Darner's [preload and worker notes](https://git.gtahub.st/TrustNo1/Darner) motivated the first change. [JustCity's buffer code](https://github.com/JustNowaa/JustCity/blob/main/crates/darner-gpu/src/ahead.rs) already overlaps the corresponding code in Leila. Don't copy it twice. A separate cache or rendering change should be justified by the captures above and tested against the same route.
