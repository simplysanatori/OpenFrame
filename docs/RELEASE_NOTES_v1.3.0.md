# OpenFrame 1.3.0

Halo: Combat Evolved in VR for the Steam Frame, running natively. This release moves OpenFrame to GOAT H1 `build-2559`. GOAT H1 is the new name of [OpenH1](https://github.com/OpenH1/goath1), the recompiled Halo I build on. That's three weeks of their work. I also put VR Setup in the pause menu. You need the maps from your own Xbox disc; no game data is included.

**VR Setup:** in a game, press **Menu** on the right controller and pick **VR SETUP**. It's also at Settings > CONTROLS > VR SETUP.

**Online:** 1.3.0 is on GOAT H1's network version 44, so it plays online with GOAT H1 builds on that version (`build-2559` and later). It can't play with OpenFrame 1.2.0: each side gets VERSION DIFFERENCE. Everyone in the game needs 1.3.0.

### Added

- **VR SETUP in the pause menu**, under SETTINGS. It opens the same pages as Settings > CONTROLS > VR SETUP. It used to be two screens deeper.

### Changed

- Contact shadows are off on the Frame (`display.contact_shadows`). The headset never shows them, but the game still worked them out every frame.
- The menus run on GOAT H1's new menu engine (`display.menu_engine = "new"`). If a page looks wrong, `display.menu_engine = "classic"` in `config.toml` brings back the old one.

### Fixed

- The rows on the HUD LAYOUT page were missing their background picture.

### What came with GOAT H1 build-2559

All of this is GOAT H1's work. I merged it and set it up for the Frame.

- Smoother baked lighting on walls and floors, without stair steps (`display.smooth_lightmaps`, on).
- Distant fences, grates and leaves keep their density instead of thinning out and shimmering (`display.alpha_coverage`).
- A sharper Assault Rifle muzzle flash, redrawn once from your own maps (`display.hd_effects`).
- Vulkan pipelines are built on up to sixteen threads. A level's dynamic lights are set up off the render thread, and screenshots are saved on their own thread.
- Fixed crashes: a looping sound fading out of range, starting with a controller connected, and Continue on some saved games.
- A crash now writes its crash record for every fatal signal.
- Dying bodies no longer fold into walls.
- A vehicle that lands on its side throws its riders, as the original game does.
- Sound fades and scripted cameras run on the game's tick, so they no longer depend on the frame rate.
- A cutscene's first cut no longer pauses.
- The ray tracing, FSR and DLSS options come with the merge. They're off and don't run in the headset.
