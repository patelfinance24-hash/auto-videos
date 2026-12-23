# तीसरी आवाज़ (The Third Call)
Realistic Hindi horror series, 6 x 30 s. Status: remade in sharp native 1080x1920; Part 1 re-rendering, Parts 2-6 staged and queued.

Cast: Naina, Kabir, Amma, Nishi (see `cast/`).
Built with Blender (bpy), the MPFB 2.0.18 extension and the CC0 / functional MakeHuman asset packs listed in `blender/makehuman-packs.txt`.

Pipeline (`blender/`): `build.py <who>` saves a rigged character, `eng.py` is the scene engine (forest, car, fog, lip-sync, acting), `house.py` the old house and props, `p1.py` the Part 1 shots, `scenes.py` + `run.py` the shots of Parts 2-6, `q.sh` renders everything listed in `queue.txt` (skips finished frames), `aud2.py` + `mix2.py` make sound and captions, `post2.py <part>` finishes the video.
Trees, plants, lantern and textures: Poly Haven (CC0), fetched with `get.py`. Voices and sound: ElevenLabs (`voices/`).
