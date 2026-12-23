# तीसरी आवाज़ (The Third Call)
Realistic Hindi horror series, 6 x 30 s. Status: script written (`SCRIPT.md`); Part 1 finished, waiting for feedback before Parts 2-6.

Cast: Naina, Kabir, Amma, Nishi (see `cast/`).
Built with Blender (bpy), the MPFB 2.0.18 extension and the CC0 / functional MakeHuman asset packs listed in `blender/makehuman-packs.txt`.

Pipeline (`blender/`): `build.py <who>` saves a rigged character, `eng.py` is the scene engine (forest, car, fog, lip-sync, acting), `p1.py` holds the Part 1 shots, `rend.sh` renders, `mix2.py` makes sound and captions, `post.sh` finishes the video.
Trees, plants, lantern and textures: Poly Haven (CC0), fetched with `get.py`. Voices and sound: ElevenLabs (`voices/`).
