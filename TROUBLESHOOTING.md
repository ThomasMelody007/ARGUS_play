# Troubleshooting

- Camera unavailable: close other apps using it, enable Windows camera permissions for desktop apps, then press C again.
- Tracking unstable: use even lighting, keep the selected limb and torso visible, and follow the per-player framing message in Settings or Motion AI.
- No swing: wait for Ready, then perform a deliberate movement. Golf and archery need a return after the draw. Use High sensitivity or record personal examples in Motion AI if needed.
- Unwanted shots: try Low sensitivity, steady your setup, and keep each simultaneous player in their own camera half. Clear and retrain inconsistent learned examples.
- Slow response: check camera FPS and frame age. Choose Fast or Balanced instead of Detail, disable Game preview, and close other camera apps. Resolution requests may not be honored by all devices.
- One player missing in split mode: the missing slot can use keyboard aim/power while the other continues using camera tracking.
- Installation fails: install Python 3.12, then rerun INSTALL.bat. Build fails: rerun INSTALL.bat, then BUILD.bat. Windows packages are also built by the GitHub Actions workflow.

- If the game shows “3D unavailable · compatibility view,” update the GPU driver, select the dedicated graphics device for ARGUS Play in Windows graphics settings, and restart the app. OpenGL 3.3 is required for 3D. The compatibility renderer is not the new 3D experience.
- If 3D feels slow, choose Balanced or Fast quality; these remain 3D while using a smaller render resolution and shadow map. Keep camera quality on Fast or Balanced if pose FPS is low.
