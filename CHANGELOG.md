# Changelog

## v0.5.0 — 3D Sports Arena

1. Replaced the default 2D perspective drawing with a real OpenGL 3.3 renderer: world-space triangle meshes, perspective camera matrices, depth buffering, dynamic shadow maps, shader-based materials and high-quality multisampling.
2. Original 3D venues for all ten sports: bowling hall with lanes/gutters/pin decks, golf range with shaped fairway/bunkers/trees, tennis court with net/fence, boxing ring with training bag, basketball arena with hoop/net, raised table tennis table, archery range, football pitch with goal/net/stands, badminton hall and darts lane.
3. Three-dimensional sports equipment including surface panels, pin meshes, balls, rackets, golf club, boxing gloves, bow/arrow and target boards. Animated pin falls, equipment swings and power-dependent projectile paths.
4. Player and broadcast camera angles (V); tracking cameras follow bowling and golf shots. Recently completed shots remain visible briefly without blocking the next turn.
5. Larger gameplay viewport, separate simultaneous 3D views, live camera/motion HUD and original scoring/AI systems retained. Basketball and darts aim targets now match their fixed center equipment.
6. High, Balanced and Fast 3D graphics settings; compatibility renderer is explicitly labeled if OpenGL 3.3 is unavailable. Cached idle frames, batched static meshes, bounded framebuffer caches and render resolution scaling.
7. Windows packaging collects OpenGL libraries and verifies the packaged renderer where an OpenGL context exists. Linux Mesa job requires actual successful render smoke tests across all ten sports and both camera angles.
8. Geometry, GPU framebuffer, desktop bridge, graphics preferences and visual shot hold regression tests.

This is an original procedural 3D arcade presentation, not photorealistic or a full regulation sports simulator. Real-world GPU speed, driver compatibility and webcam accuracy still depend on hardware; hosted Windows runners may lack OpenGL 3.3 and therefore cannot verify actual Windows GPU frames.

## v0.4.0 — Motion and Arena Overhaul

1. Smart Motion: sport-specific temporal gesture segmentation with steady setup, directional travel, release, cooldown and discontinuity cancellation, without personal training.
2. Golf and archery distinguish draw/backswing from release. Relative depth assists punches, throws and kicks; smoothed body scale and calibrated aim reduce distance-dependent drift.
3. Learned Motion AI trims idle sections, accepts varied tempos and estimates power relative to personal examples. Existing profiles remain readable.
4. Live camera quality, framing, latency and FPS information; motion rehearsal with action progress and recognition feedback before gameplay.
5. Per-player left/right preferences using both detected limbs. Split-zone players retain independent controls, and keyboard fallback works for a missing player without affecting the tracked player.
6. Fast, Balanced and Detail camera modes; Detail requests full models in both split zones and higher capture resolution. Optional gameplay preview saves UI processing.
7. 45-second Challenge mode, shot streaks and bonus scoring; separate local challenge records. Regular scoring unchanged.
8. Original sport-specific arena lighting, equipment, surfaces, aim guides, trajectory effects and improved timing/turn/score displays.
9. Safer timestamp validation, atomic match-history writes and calibrated turn resets.
10. Expanded regression suite and packaged executable replay of 30 synthetic sport actions across 15, 30 and 60 FPS.

Limitations: Smart Motion is a sport-aware rule/trajectory engine backed by local pose AI; the optional learned classifier uses personal examples, not a universal video model. Camera accuracy, actual latency and performance are not hardware-validated. Games remain original perspective-rendered arcade challenges, not regulation simulations or full 3D.

## v0.3.0 — Learnable Motion AI

1. Local temporal action recognition from body-normalized joint trajectories with dynamic time warping.
2. Motion AI screen: countdown, guided capture, three-example minimum, player-specific profiles and reset.
3. Learned shot detection and power estimation for every sport; normal threshold controls remain available before training or when learned AI is disabled.
4. Separate sport, handedness and player profiles; split and turn-based multiplayer routing.
5. Reject still, incomplete, invalid and discontinuous demonstrations; clear partial recognition on tracking loss, turn changes and camera restart.
6. Save only normalized movement templates locally; no camera footage or network services.
7. Regression coverage for matched versus wrong-direction actions, idle motion, profile isolation, tracking loss and headless gameplay routing.

Learned AI is a lightweight example-based classifier, not a general video understanding model. It needs three personal demonstrations per sport and player/hand. Real webcam accuracy has not been hardware-validated.

## v0.2.1 — Motion stability

- Adaptive landmark smoothing, body-scale normalization and outlier rejection.
- Debounced gestures, cooldown, timestamp validation and tracking-loss cancellation.
- Capture and inference on a background worker; gameplay consumes only fresh, unique packets. Cached preview images reduce rendering work.
- More accurate balanced single-person pose model, lightweight Fast setting, improved mirrored handedness, confidence gating and split-zone aspect correction.
- Multi-frame neutral calibration, sensitivity controls, camera FPS and processing-age display.
- Regression tests cover camera rates from 10 to 60 FPS, landmark spikes, calibration, repeated/stale packets and cleanup.

Real webcam performance depends on hardware and room conditions; software tests use synthetic inputs.

## v0.2.0 — Expanded Sports Arena

1. Projectile physics and debounced gesture framework.
2. Ten sport definitions, timed shot simulation and distinct playfields.
3. Solo, CPU, local two-player, four-player, split-zone simultaneous, and practice sessions.
4. Body-relative sport-specific gestures and left/right handed input.
5. Split camera zones, skeleton preview, calibration and disconnect handling.
6. Original perspective arenas, animated ball flight and bowling pin collisions.
7. Saved settings, fullscreen, camera index, round length and difficulty.
8. Redesigned desktop menus, sport thumbnails, scoreboards and results.
9. Local match history, personal bests, achievements and player names.
10. Ten-sport local Cup tournament with normalized standings.
11. Original synthesized sound effects and app icon.
12. Expanded automated tests, full-match UI smoke test and Windows executable packaging check.

Limits: arcade target scoring rather than full regulation sport simulation; perspective-rendered 2D graphics rather than a full 3D engine; split-camera mode requires each player to remain in their assigned half. Physical webcam recognition is not hardware-validated by CI.

## v0.1.0 — Initial playable release

1. Python project and deterministic scoring rules.
2. Local camera pose input and optional keyboard controls.
3. Original 2D bowling, golf and tennis game views.
4. One or two player turn based matches, five rounds, scores and winners.
5. Windows launch/build scripts, tests and CI workflow.

Known limits: only one person can be tracked at once; webcam and executable need verification on Windows hardware.

### Follow-up changes

- Local match history stores only the sport and player scores; the menu shows the latest result.
- Expanded tests for full matches and corrupt local history.
