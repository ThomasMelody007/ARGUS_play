# Development

Run `python -m pip install -e .`, then `python -m unittest discover -s tests -v`. Headless menu smoke: `python -m argus_play.app --smoke-test`. Synthetic motion replay: `python -m argus_play.app --motion-smoke-test`. Pose model smoke: `python -m argus_play.app --pose-smoke-test`. Use BUILD.bat on Windows for a packaged directory. CI runs these checks on the packaged executable.

CameraTracker supplies body-relative landmarks and optional alternate limbs per fixed camera zone; CameraWorker publishes the latest packet. SportAction segments the active limb movement; Recognizer classifies personal temporal examples. Session manages deterministic rules and scoring, while pygame handles original perspective arcade rendering. No physical webcam accuracy claims should rely solely on the synthetic tests.

The v0.5.0 renderer uses ModernGL and glcontext. Mesh primitives, scene construction, dynamic equipment and rendering are separated in mesh3d.py, scenes3d.py, scene_motion.py and renderer3d.py; graphics.py bridges the framebuffer into the desktop interface. Run `python -m argus_play.app --3d-smoke-test` to render 20 frames across all ten sports and two camera angles. Exit 77 means the machine cannot create an OpenGL 3.3 context; the Linux Mesa CI job requires exit 0. Set ARGUS_FORCE_3D=1 to exercise the desktop renderer with SDL's dummy driver.
