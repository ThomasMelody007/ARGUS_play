# Controls

- C: toggle camera, K: calibrate neutral position, F11: fullscreen, P: pause, Esc: menu.
- Arrows: aim/power; Space: shoot. In simultaneous mode player two uses A/D aim, W/S power, Enter shoot.
- Bowling: low hand then lift. Golf / tennis / table tennis / badminton / archery / darts: draw hand sideways then return across the body. Basketball: lower then lift hand. Football: lift foot from a knee-relative position. Boxing: draw back then extend.
- Camera gestures are approximate arcade controls. Use the on-screen aim, power and timing indicators; each sport has its own target and ideal power.
- Split camera: stand in assigned left/right halves. Local two-player and party modes alternate turns.

### Motion stability
- Settings → Camera: Balanced or Fast. Balanced uses a higher-accuracy single-person model; Fast reduces camera resolution and model complexity.
- Sensitivity: Low reduces accidental triggers; High makes smaller movements count; Normal is the default.
- K calibrates from multiple samples. Stand still until confirmation. Recalibrate after switching camera, handedness, game or split mode.
- If confidence is lost, the game retains the last aim but cancels the swing. Fresh tracking is needed for the next shot.

### Learned Motion AI
- Pick the sport and multiplayer mode first, then open Motion AI and select your player.
- Enable the camera, record three complete gestures for the selected sport and hand. Start after the countdown and complete the movement within the recording window; keep the limb in view.
- The game uses learned action recognition only when the selected profile has at least three examples and Learned AI is on. Clear examples to start over or switch the feature off.
- In two-player simultaneous mode train each person in their assigned half; in turn-taking modes train each player individually in the camera view.

### Smart Motion (default from v0.4.0)
- Stand in view and wait for Ready. Set your aim while holding a steady pose, then perform one complete gesture. Aim is held during the smart swing.
- Bowling, basketball and football: upward or forward release. Golf and archery: deliberately draw sideways and return. Tennis, table tennis and badminton: sideways sweep. Boxing and darts: forward extension or directed hand travel.
- Motion AI shows live rehearsal feedback. Learned AI overrides Smart Motion only for a trained player/sport/hand profile. Switch both off to use classic controls.
- Choose individual hands on Players, and use Detail only if camera FPS remains adequate. Disable Game preview if rendering is slow.
- Challenge: choose any sport, then select Challenge; accurate consecutive shots earn streak bonuses during a 45-second timer.

### 3D graphics and cameras
- V: switch Player and Broadcast views during a match. Bowling and golf follow the shot in Player view.
- Settings → Graphics: High, Balanced or Fast for OpenGL 3D; Compatibility selects the legacy 2D renderer. If the OpenGL context cannot initialize, the interface indicates compatibility mode.
- The motion/keyboard controls and all player modes are unchanged. Disable the webcam preview in Settings for a clearer arena view.
