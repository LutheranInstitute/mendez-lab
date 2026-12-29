# ORIGIN · stage 2 · Río Grande (real data)

Bakes the real river for ORIGIN's terrestrial stage (Laredo → Gulf at Boca Chica).

- `chain.py` / `low.py`: orders USGS NHD flowlines (public domain) into one line, ~578 km.
- `bake.py`: resamples to 512 points, turns real bends into the game's lateral offset, finds each town's position along the river, and samples relief 1.5–17 km from each bank from AWS Terrain Tiles (Terrarium; SRTM, USGS 3DEP and others, attribution per tilezen/joerd). Output `rio.json` (~16 KB), inlined into the game.

Texas = left bank (gold contours), México = right bank (green), flying east. Heights are exaggerated. MIT, #opensourceware.
