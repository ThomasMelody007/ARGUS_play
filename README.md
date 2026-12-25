# ARGUS Play

Original webcam sports arcade for Windows. Bowling, golf and tennis are five-round arcade games. One or two players can take turns with one camera.

## Install and play

Install Python 3.12, then run `INSTALL.bat` and `RUN.bat`. Alternatively: `python -m pip install -e .` then `python -m argus_play.app`. Press C to toggle the camera. Keep shoulders and right wrist visible; move your right hand to aim, raise it to charge, then lower it to shoot. Space shoots; arrow keys aim and change power when the camera is off. Escape returns to the menu. Windows camera permission must be enabled.

## Privacy and limits

Frames are processed locally and never stored or uploaded. Two players alternate turns because the tracker recognizes one person at a time. Game physics and scoring are simple 2D arcade approximations, not sport analysis. Leave space to move safely. Run `python -m unittest discover -s tests -v` for tests.

Completed match scores are kept locally in the user's ARGUS Play history file (under Windows LocalAppData). No camera images are saved. The menu shows the most recent match.
