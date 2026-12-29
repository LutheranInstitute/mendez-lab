# warp/wind · el viento de ORIGIN 🌤️

`bake_wind.py` simula viento 2D incompresible (stable fluids) con NVIDIA Warp y guarda un campo pequeño en bucle (24×24, 32 cuadros, int8, 36 KB) que ORIGIN lee para mover nubes, curvar la estela y sacudir el jet.

Corre en CPU (unos 7 s; sirve el droplet de 2 vCPU):

```
pip install warp-lang numpy
python bake_wind.py      # escribe wind.json
```

Warp: Apache-2.0 © NVIDIA Corporation. Este código: MIT.
