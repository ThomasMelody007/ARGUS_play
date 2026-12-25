# Development

Run `python -m pip install -e .`, then `python -m unittest discover -s tests -v`. Headless menu smoke: `python -m argus_play.app --smoke-test`. Synthetic motion replay: `python -m argus_play.app --motion-smoke-test`. Pose model smoke: `python -m argus_play.app --pose-smoke-test`. Use BUILD.bat on Windows for a packaged directory. CI runs these checks on the packaged executable.

CameraTracker supplies body-relative landmarks and optional alternate limbs per fixed camera zone; CameraWorker publishes the latest packet. SportAction segments the active limb movement; Recognizer classifies personal temporal examples. Session manages deterministic rules and scoring, while pygame handles original perspective arcade rendering. No physical webcam accuracy claims should rely solely on the synthetic tests.
