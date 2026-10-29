# Simplicity in Ants — Pygame version

This is a local Pygame recreation of the supplied Scratch project `Simplicity in Ants.sb3`.
It includes converted PNG copies of the original SVG costumes and the project's WAV assets.

## Run it on Debian

Pygame must be installed for the Python interpreter you use. From this folder:

```bash
python3 -m pip show pygame
python3 main.py
```

If Pygame is missing and you are using Debian's system Python, try:

```bash
sudo apt update
sudo apt install python3-pygame
python3 main.py
```

## Controls

- **Space** — start the moving ant/trail behavior.
- **E** — send the Clear Wave from right to left; ants it crosses disappear.
- **S** — change the trail generation speed.
- **R** — restart the simulation.
- **Esc** — quit.

## Conversion notes

The Scratch project uses 7 targets: Stage, Antony, Movement, Lines, Antonio, Clear Wave, and caves&cliffs. Its scripts use pen drawing, broadcasts, clones, random movement, costume changes, and collision checks. This Python version recreates the core idea with the original visual assets, random trail drawing, roaming ants, cave obstacles, and the clear-wave action.

Scratch and Pygame have different scheduling and sprite/clone systems, so timing and some collision/clone behavior are approximations rather than a perfect block-by-block translation. Treat this as a first converted version to run and test; if a behavior differs from the original, we can refine `main.py`.
