# ARGUS Play — Sports Arena
Original Windows desktop motion-controlled sports arcade with real 3D venues and local camera AI.

## Play
Choose bowling, golf, tennis, boxing, basketball, table tennis, archery, football, badminton or darts. Each is an arcade target or timed-shot challenge. Modes: solo, CPU, two players, four-player party, simultaneous two-player, unlimited practice, a 45-second Challenge and a ten-sport local Cup. Scores, achievements, names and settings are local.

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
As of v0.5.0, the default is a real OpenGL 3D renderer. Gameplay remains arcade scoring rather than full regulation simulation. Camera tracking uses local pose estimates and fixed zones, not persistent person identity. Real webcam accuracy varies and cannot be verified without a physical camera. No footage is stored or transmitted.

## Smoother camera tracking (v0.2.1)
Open Settings and choose Balanced for the higher-accuracy single-player model, or Fast if camera FPS is low. Split-screen uses the lightweight model. Start with Normal sensitivity, use Low for excessive triggers or High for missed gestures. Turn camera on and stand where your upper body (or entire leg for football) is visible. Hold a relaxed neutral pose and press K; stay still until calibration completes. The Settings preview displays tracking FPS and frame age. Brief loss of a player holds the last aim and cancels any incomplete gesture; stale frames never trigger a shot. A new gesture is required after tracking returns.

## Learnable Motion AI (v0.3.0)
- Choose a sport and player mode under Sports, open **Motion AI**, select the player, and enable the camera. In turn-based modes, the selected player stands alone in view; in simultaneous mode, stand in your assigned camera half.
- Select **Record gesture**, wait for the two-second countdown, then perform one complete sport action during the two-second recording. Keep the relevant limb in view. Repeat at least three times, then return to Sports and play.
- The game compares the live sequence of body-relative limb positions against your examples instead of firing on a single movement threshold. It estimates shot power from movement and tempo; aim remains body-relative.
- Each player, sport and handedness has separate examples. Up to five recent recordings are kept per profile. Clear examples to retrain or switch Learned AI off to use the standard controls. Untrained profiles automatically use Smart Motion as of v0.4.0 (or classic controls if Smart Motion is off).
- This is local example-based action recognition on MediaPipe landmarks, not a cloud video AI or a pretrained universal sports recognizer. Real camera performance still depends on visibility, lighting and frame rate.

## Motion and Arena Overhaul (v0.4.0)
- **No training required:** Smart Motion operates on a sequence of body-relative landmarks. Wait for Ready, then perform the sport gesture. Golf/archery require a backswing/draw followed by a release; bowling/basketball/football require upward or forward travel. Use Motion AI to rehearse and see the recognition feedback.
- Learned AI uses three or more recorded examples for the current sport, player and hand. It takes priority when enabled and trained. If not trained, Smart Motion is used; switch both controls off for classic threshold-based motion.
- Players can choose individual left/right preferences under Players. Default inherits the global Settings hand. In simultaneous mode each stays in their assigned half; in turn-based play take turns in the camera view.
- Camera settings: Fast requests 480×360 and lightweight models; Balanced requests 640×480 with full single-person and lightweight split models; Detail requests 960×720 and full models in both zones. Actual camera resolution and rate may differ. Disable Game preview to reduce UI work.
- Challenge starts a 45-second solo score attack in the selected sport, with streak bonuses for accurate shots. Its personal bests are kept separate from ordinary match scores.
- All ten sports have original equipment and arena visuals, guide dots, flight trails, shot/streak feedback and court timing indicators.
- Windows CI replays 30 synthetic motion actions inside the packaged executable and verifies pose model initialization. Physical webcam validation remains necessary for claims about real-world tracking accuracy.

## 3D Sports Arena (v0.5.0)
- All ten sports now render real, lit 3D mesh environments, equipment and targets. Movements drive animated shots, with a ball-following camera in bowling and golf. Press V during a match to switch between Player and Broadcast camera views.
- Settings → Graphics: High (native viewport, up to 4× MSAA and larger shadow map), Balanced (85% viewport), Fast (65% viewport), or Compatibility (legacy 2D). All of High, Balanced and Fast require OpenGL 3.3; the interface shows a visible compatibility label if the driver cannot create the required context.
- Update via UPDATE.bat or download the newest complete Windows artifact; the graphics dependencies are included in the packaged application. Keep the extracted application directory together.
- The game retains the ten sports, AI motion controls, learned profiles, split-screen and turn-based multiplayer, Cup and Challenge. The new original 3D visuals are procedurally modeled, not photorealistic/AAA production assets.
- Real rendering is exercised with Mesa on Linux; Windows CI verifies the executable and checks 3D frames when a context is available. Physical webcam and target GPU performance are not verified by these tests.
