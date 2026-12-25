# Changelog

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
