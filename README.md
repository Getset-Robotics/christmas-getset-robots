# Three robots and a tree

A Christmas living room in NVIDIA Isaac Sim, by [Get Set Robotics](https://getsetrobotics.com), with three kinds of robot:

- **MicroDuck** (Pollen Robotics): three walk round the tree in Santa hats.
- **Reachy Mini** (Pollen Robotics and Hugging Face): two sing along on the coffee table, heads nodding on the beat.
- **[Cosmo Owl](https://getsetrobotics.com/explore/cosmo-owl)** (Get Set Robotics): our two-armed robot shows two presents to the room.

[![The living room with the tree, two Reachy Minis and Cosmo Owl](media/three-robots-christmas-poster.jpg)](media/three-robots-christmas.mp4)

**[Watch the film](media/three-robots-christmas.mp4)** (33 seconds, with sound).

## What you need

- Linux and an NVIDIA RTX GPU
- [Isaac Sim 5.1](https://docs.isaacsim.omniverse.nvidia.com/5.1.0/index.html) in `~/isaacsim`, or set `ISAACSIM_ROOT` to its folder
- git with git-lfs, ffmpeg, and Python 3.10 or newer for the music and titles
- About 2.5 GB of disk space for the models

Cosmo Owl's model isn't public. Without it, the scene runs with MicroDuck and Reachy Mini only.

## Set up

The models aren't in this repository, because each has its own licence. These commands fetch them from their makers:

```bash
./scripts/get_nvidia_assets.sh        # room, tree, materials and MicroDuck
./scripts/get_reachy_mini.sh          # Reachy Mini's URDF and meshes
env -u PYTHONPATH ~/isaacsim/python.sh scripts/import_reachy_mini.py    # URDF -> USD
```

## Run

```bash
./run.sh --version 3                                     # live in the Isaac Sim window
./run.sh --headless --version 3 --ad-stills output/stills # two pictures per shot
```

To make the film:

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
mkdir -p output/ad
./run.sh --headless --version 3 --cam ad --record output/ad/christmas_ad_v3_raw.mp4
.venv/bin/python scripts/make_music.py output/ad/christmas_ad_v3_music.wav 3
.venv/bin/python scripts/make_ad.py 3                    # output/ad/christmas_ad_v3.mp4
```

The titles name Cosmo Owl, so change them in `scripts/make_ad.py` if you film without it.

Versions 1 and 2 of the scene have more robots (LeKiwi, reBot Arm, SO-101, XLeRobot and others). Their code is here, but
you would have to collect those models yourself.

## How it works

- **The robots are animated, not simulated.** There is no physics and no trained policy. `scripts/puppet.py` reads each
  robot's joints from its USD file and computes where every part goes for the chosen joint angles.
- **MicroDuck:** `scripts/duck_gait.py` plans the footsteps and solves the leg angles with inverse kinematics. The standing
  foot moves back at exactly walking speed, so the feet don't slide.
- **Reachy Mini:** the head sits on six motor-driven rods. All six are solved for every frame.
- **Cosmo Owl:** inverse kinematics gives the key poses, and the arms move smoothly between them.
- **The tree:** `scripts/tree_envelope.py` measures how far the branches reach, so the 78 baubles and 230 lights sit on the
  branch tips.
- **The music:** `scripts/make_music.py` synthesises *Jingle Bells* (J. L. Pierpont, 1857) at 140 beats per minute. The
  camera cuts use the same tempo.

| File | What it does |
| --- | --- |
| `scripts/christmas_scene.py` | the room, robots, lights, cameras and recording |
| `scripts/puppet.py` | moves a robot from its joint angles |
| `scripts/duck_gait.py` | MicroDuck's walk, saved in `assets/duck_gait.json` |
| `scripts/make_music.py`, `scripts/make_ad.py` | the soundtrack, then the titles and final edit |

## Credits and licences

| What | From | Licence |
| --- | --- | --- |
| MicroDuck model | [Pollen Robotics](https://github.com/pollen-robotics/microduck), through NVIDIA's Isaac Lab assets | CC BY-NC-SA 4.0 (non-commercial) |
| Reachy Mini | [Pollen Robotics and Hugging Face](https://github.com/pollen-robotics/reachy_mini) | Apache-2.0 |
| Cosmo Owl | Get Set Robotics | model not public |
| Room, tree, lamp and materials | NVIDIA SimReady, Vegetation, ArchVis and Base Materials | NVIDIA's terms |
| Geist fonts | Vercel | SIL Open Font License 1.1 |

The film and pictures show MicroDuck, so its non-commercial licence matters if you reuse them. The Get Set Robotics name and
logo belong to Get Set Robotics. Showing these robots doesn't imply their makers' endorsement. NVIDIA and Isaac Sim are
trademarks of NVIDIA Corporation.
