# Troubleshooting

- Camera unavailable: close other apps using it, enable Windows camera permissions for desktop apps, then press C again.
- Tracking stops: use bright, even lighting; keep upper body and right wrist in frame. Space remains available as a fallback.
- Installation fails: install Python 3.12, then rerun INSTALL.bat. The app needs packages from requirements.txt.
- Build fails: rerun INSTALL.bat, then BUILD.bat. Windows packages are also built by the GitHub Actions workflow when available.
- Slow response: close other camera software and lower capture resolution in tracking.py. Performance depends on the PC and camera.
