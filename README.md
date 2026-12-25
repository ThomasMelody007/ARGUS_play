# ARGUS Play — Sports Arena
Original Windows desktop motion-controlled sports arcade.

## Play
Choose bowling, golf, tennis, boxing, basketball, table tennis, archery, football, badminton or darts. Each is an arcade target or timed-shot challenge. Modes: solo, CPU, two players, four-player party, simultaneous two-player, unlimited practice, and a ten-sport local Cup. Scores, achievements, names and settings are local.

## Install
Install Python 3.12, run INSTALL.bat, then RUN.bat. Existing clones can run UPDATE.bat. Or download the Windows artifact from the latest successful GitHub Actions run and extract the complete folder before opening ARGUS_Play.exe.

## Controls
- C: camera on/off; K: camera calibration (hold a comfortable neutral pose).
- F11 fullscreen; P pause; Esc return to menu.
- Arrow keys adjust aim and power, Space shoots. In simultaneous mode, player two uses WASD and Enter.
- Follow the gesture prompt for each sport. Set handedness and camera index in Settings. Use keyboard if the camera cannot track you.
- In simultaneous mode, each person stays in one camera half. In four-player mode, take turns. Keep clear space around players.
- The timing bar shows when to hit for court games and boxing.

## Build and verify
Run BUILD.bat on Windows, or inspect the Windows tests and build workflow. The automated tests cover match rules, physics, gestures, synthetic tracking, settings, history, and headless menu/gameplay. CI also launches the packaged executable in smoke-test mode.

## Limits
This is a perspective-rendered arcade, not a full 3D engine or regulation simulation. Camera tracking uses local pose estimates and fixed zones, not persistent person identity. Real webcam accuracy varies and cannot be verified without a physical camera. No footage is stored or transmitted.
