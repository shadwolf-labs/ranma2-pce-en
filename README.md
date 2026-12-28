# Ranma ½: Toraware no Hanayome (PC Engine CD-ROM², NCS 1991) - English translation

English fan translation of *Ranma ½: Toraware no Hanayome* (らんま½ 捕われの花嫁, NCS / Masaya, NSCD 1006) by shadwolf-labs. Version 1.1.
The other two Ranma ½ PC Engine games have their own repositories: [ranma1-pce-en](https://github.com/shadwolf-labs/ranma1-pce-en) (Ranma ½) and [ranma3-pce-en](https://github.com/shadwolf-labs/ranma3-pce-en) (Datou, Ganso Musabetsu Kakutou-ryuu!).

**Also known as:** Ranma 1/2: The Captured Bride. **Platform:** PC Engine CD (TurboGrafx-CD / TurboGrafx-16 CD).

![](screenshots/01_part3.png)

| | | |
|---|---|---|
| ![](screenshots/03_signs.png) | ![](screenshots/04_story.png) | ![](screenshots/05_kick.png) |
| ![](screenshots/06_intro.png) | ![](screenshots/07_fight.png) | ![](screenshots/08_credits.png) |
| ![](screenshots/09_the_end.png) |  |  |

## What is translated
- The game's text: dialogue, narration, menus, the Look/Talk lists, the save and load screens.
- The eight fights: their text and their own command icons.
- The command icons of all three chapters (Look, Talk, Touch, Think, Fight, Move, Save/Load) and the small logo of the game frame.
- The title screen and its menu (NEW GAME / CONTINUE), "Translation by shadwolf-labs" on the title.
- The PART title cards of all three chapters.
- Every spoken line in the voiced scenes that have no text on screen, as English subtitles (not the songs).
- The ending credits, "To be continued" and "The End", and the place caption that opens chapter 3.
- The panda's signs, and the hand-drawn shouts in the opening chase, as captions.
- Names follow the official English (Viz) versions.

## Needs the Super System Card 3.0
The translation requires the Super System Card 3.0 (a Super CD-ROM², a Duo, or a System Card 3.0 / TurboGrafx
Super System Card 3.0; the Japanese and US cards both work). This is a change from the original game, made
necessary by the translation: the English subtitles, text and the code that shows them live in the extra memory
(Super RAM) that only the 3.0 card has. On an older card the game shows a message saying so and goes no further.

## Patching
Apply the patch to the original, unpatched disc image, not to one patched with 1.0. Emulator save states made with
1.0 should not be used with 1.1; use the game's own saves.

Download the patches from the [v1.1 release](https://github.com/shadwolf-labs/ranma2-pce-en/releases/tag/v1.1) and apply
them with an xdelta patcher (Delta Patcher, xdelta3, xdeltaUI or Rom Patcher JS):

- **Redump set** "Ranma 1-2 - Toraware no Hanayome (Japan)" ([redump 31786](http://redump.org/disc/31786/), 37 tracks): apply the Track 02 patch to
  the Track 02 .bin. Original Track 02 CRC32 `a87fe379`. Only the data track changes; the audio tracks and the .cue stay as they are.
- **Single .bin** of all 37 tracks (266,566,272 bytes, CRC32 `e0433c3d`, e.g. from `chdman extractcd`): apply the single-bin patch.

Full instructions and all checksums (original and patched) are in `README.txt` in the release; the zip has
every file with its full name.

## This repository
The tools used to make the translations of all three games (Python): subtitle engines for the voiced scenes
(`tools/r1_engine.py`, `tools/r2_engine.py`, `tools/r2_subs.py`, `tools/r3_engine.py`), the memory surveys that
decide where each subtitle can go (`tools/vsurvey.py`, `tools/r1_params.py`), picture and text patches, disc
builders (`tools/r1_build.py`, `tools/r2_build.py`, `tools/r3_build.py`), emulator test automation
(`tools/gg.py`, Geargrafx) and the release patch maker (`tools/make_release.py`, `tools/smallpatch.py`). Technical notes in `NOTES.md`,
translation and engineering decisions in `docs/DECISIONS.md`, names in `docs/GLOSSARY.md`. No game data or game
script is included.
