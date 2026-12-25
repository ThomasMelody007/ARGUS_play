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

## Smoother camera tracking (v0.2.1)
Open Settings and choose Balanced for the higher-accuracy single-player model, or Fast if camera FPS is low. Split-screen uses the lightweight model. Start with Normal sensitivity, use Low for excessive triggers or High for missed gestures. Turn camera on and stand where your upper body (or entire leg for football) is visible. Hold a relaxed neutral pose and press K; stay still until calibration completes. The Settings preview displays tracking FPS and frame age. Brief loss of a player holds the last aim and cancels any incomplete gesture; stale frames never trigger a shot. A new gesture is required after tracking returns.

## Learnable Motion AI (v0.3.0)
- Choose a sport and player mode under Sports, open **Motion AI**, select the player, and enable the camera. In turn-based modes, the selected player stands alone in view; in simultaneous mode, stand in your assigned camera half.
- Select **Record gesture**, wait for the two-second countdown, then perform one complete sport action during the two-second recording. Keep the relevant limb in view. Repeat at least three times, then return to Sports and play.
- The game compares the live sequence of body-relative limb positions against your examples instead of firing on a single movement threshold. It estimates shot power from movement and tempo; aim remains body-relative.
- Each player, sport and handedness has separate examples. Up to five recent recordings are kept per profile. Clear examples to retrain or switch Learned AI off to use the standard controls. Untrained profiles automatically use standard controls.
- This is local example-based action recognition on MediaPipe landmarks, not a cloud video AI or a pretrained universal sports recognizer. Real camera performance still depends on visibility, lighting and frame rate.
