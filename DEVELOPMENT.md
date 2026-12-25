# Development

Run `python -m pip install -e .`, then `python -m unittest discover -s tests -v`. A headless Linux smoke check can use `SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy python -m argus_play.app` and quit with a posted pygame QUIT event. Use BUILD.bat on Windows for a packaged directory. Test a real camera on Windows before claiming webcam support is verified on that hardware.

The rules module is deterministic so match logic can be tested without a camera. The tracker returns one pose and does not identify two people simultaneously. The pygame app handles menus and the 2D arcade playfield.
