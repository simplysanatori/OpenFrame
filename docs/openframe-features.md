# OpenFrame features

Features OpenFrame (the Steam Frame fork of OpenH1) adds to OpenH1's VR mode,
where each came from, and how to turn it on. Each is set in `config.toml`
(the `vr.*` keys below) or in VR Setup: MOVEMENT AND COMFORT..., HANDS AND
WEAPONS... (and its FISTS AND GRABBING...), HUD... (WRIST HUD..., HUD
LAYOUT...) and PLAYER....
Every one is off, or as OpenH1 had it, until you choose it, apart from eight
things that are on from the start: the third person's hold on the turning
stick, the HUD's corners placed for the Frame, no magazine eject on the
stick, your body's shadow, the hands keeping their angle on a vehicle's
controls, smooth turning in a vehicle's seat, blood layers, and the grenade
in the hand at the size it is thrown at.

The VR Setup menu (the pause menu's VR SETUP; Settings > CONTROLS tab > VR
SETUP, in the CONTROLLER section; also at the foot of the player profile
menu) is a tree of pages of one purpose each:

- VR SETUP: AIM, GAMEPAD VIEW, then DISPLAY..., HUD..., PLAYER..., MOVEMENT
  AND COMFORT..., HANDS AND WEAPONS...
- DISPLAY: refresh rate, resolution, foveation and its size, late latch,
  menu distance and width.
- HUD: HUD STYLE (visor, wrist, hidden), HUD SHAPE, size, distance, depth,
  wrap, lag, then VISOR LOOK... (glow, glass, reacts, helmet rim, visor
  shade, shield effects and energy), WRIST HUD... (size, three offsets) and
  HUD LAYOUT... (inset, all, ammo, shields, tracker).
- PLAYER: dominant hand (left-handed players: LEFT), swap sticks, position,
  eye height, physical crouch, world scale, auto recentre, held lean, death
  view.
- MOVEMENT AND COMFORT: turning, snap angle, smooth speed, vignette and its
  strength, sprint and its speed, vehicle view, third person and its
  distance, parkour, slide momentum, wall jump, bullet time and its speed,
  then GESTURES... (bullet time binding, third person binding).
- HANDS AND WEAPONS: hands, two-handed aim, aim assist, scopes, holsters,
  reload by hand, swing to melee, grenade throw, haptics, then FISTS AND
  GRABBING... (fists, punch speed and damage, deflect shots, weapon pull
  and range, hand swap, prop throw and strength, grab world).

## Ported from HaloCE-DecompRemix-VR

Ported from moistman42069's HaloCE-DecompRemix-VR
(<https://github.com/moistman42069/HaloCE-DecompRemix-VR-PC-Android>,
AGPL-3.0-or-later, as OpenH1 is), re-implemented on OpenH1's VR layer
(`port/linux/src/vr.c`, `port/linux/game/vr_comfort.c`): the two VR layers
share almost no code, so mostly the ideas and the tuning were carried over;
the few functions whose lines came across say so at their top.

### Fists: punch and parry

`port/linux/game/vr_fists.c`, once a tick (`source/game/game.c`, a marked
port change), the hands from `port/linux/src/vr.c`.

- Punch: swing the hand without the weapon (or the weapon's hand while you
  hold no weapon) past `vr.fist_speed` into an enemy. The fist's path over
  the tick, carried on a little, must pass within reach of the enemy's body
  (its pelvis to its head, as the game's aim assist has it, plus 16 cm), in
  sight. The hand's own speed counts (the room's: walking, turning or a
  turn of the body is no punch). One blow a swing: the game's melee damage
  of the weapon in hand (an empty hand's, the game's unarmed blow), half to
  one and a half times as strong as the swing is fast, times
  `vr.fist_damage`, and less on the harder difficulties (moistman42069's
  0.8, 1, 1.3, 1.6 by difficulty); the enemy is shoved along the punch by
  its mobility. With `vr.fists` and no weapon in hand, the weapon hand's
  swing is a fist's, not `vr.melee_gesture`'s B.
- Hard punch: a blow of 1.2 or more (a swing near twice `vr.fist_speed`)
  staggers the enemy for a second: lifted off its feet a moment (the game's
  airborne stumble), slowed (the game's own stun), and unable to begin a
  melee attack (`source/units/units.c`, a marked port change). Never a
  Hunter, nor an Elite whose shields hold.
- Parry: swipe a hand across an enemy's blow (at least 1.8 m/s, half of it
  across the line from your eyes to the enemy), the hand 10 to 60 cm before
  your eyes toward it, in the ticks before the blow lands (eight on Easy to
  four on Legendary). None of the blow is dealt
  (`source/objects/damage.c`, a marked port change), the enemy is staggered
  a second, the HUD says "Parry". The weapon's hand parries too; the other
  not while on the foregrip.
- Keys: `vr.fists` (default `false`), `vr.fist_speed` (metres a second, 1
  to 4, default `2.0`, moistman42069's MELEE SPEED), `vr.fist_damage` (of
  the weapon's melee blow, 0.1 to 1, default `0.33`: moistman42069's ENEMY
  HEALTH of 3).
- Input: gestures only (a swing, a swipe); nothing bound. A hand's punch
  and a parry pulse it.
- Where: the first player, on foot, alive, the controllers aiming, in a game
  of this computer alone (never online, split screen or with bots); enemies
  only (no allies).
- Elsewhere (online, split screen, with bots): a punch, as above (past
  `vr.fist_speed`, the hand free, not carried by the head), is the game's
  melee, pressed as B is (`fist_melee` in `port/linux/src/vr.c`, the path
  `vr.melee_gesture`'s swing takes): the game's own input, predicted and
  sent as the button is, nothing of the fists' own (no blow, stagger or
  parry). Once a swing; not within 0.6 s of the last melee by either hand
  (a punch and a swing of the weapon together melee once), nor within
  0.4 s of the hand holding the foregrip, a magazine, a grenade or a
  holster's grip, of a throw or a reload, or of a press of a control; nor
  a hand drawn back toward the body (a reach for a pouch), as for the
  weapon's swing. Its hit knocks the punching hand. No setting of its own:
  `vr.fists` on is this.
- Not carried over: moistman42069's lunges, combos, counters and their
  warnings, takedowns, blocks, combat moves, hit highlights, knockdowns
  (ragdolls on Jolt) and body contact on the bones: the body here is the
  aim assist's pill, and a strong hit's stagger the game's own stun and
  stumble.

### Shot deflection

`port/linux/game/vr_deflect.c`, its hands from `vr_fists.c`'s tick (the
free hands from `port/linux/src/vr.c`), asked by the game's projectile
update in each pass of a shot's travel (`source/items/projectiles.c`, a
marked port change), in sub-steps as at 30.

- Block: the gun in the weapon's hand is a body, a capsule from a little
  behind the grip along the controller's aim, as long as the weapon's model
  (its radius times 0.4 behind and 1.5 ahead, 6 to 25 cm and 25 to 75 cm),
  4 cm round. Held still in a shot's path it glances the shot off its
  surface: mirrored about the surface there, keeping 85% of its speed (a
  bullet 70%, a grenade 45%).
- Swing: the gun, or a free fist (the hand without the weapon, not on the
  foregrip nor holding anything; the weapon's hand while it holds none),
  moving past 1.2 m/s bats a shot it meets along the swing, at the shot's
  speed or the swing's, whichever is faster. The fist's path over the tick
  is the body, 5 cm round.
- By kind, from the projectile's tag (never its name): plasma, needles and
  vehicles' bolts by any of them; bullets only off the gun; grenades batted
  or bounced; rockets and fuel rods only by a hard swing (2.5 m/s), never a
  block; tank shells, mortars, beams and flame never. Each shot is
  deflected once.
- The deflected shot is the player's (its damage and kills, its team); it
  no longer tracks its target, can strike the one who fired it, and not the
  player. The hand that met it pulses (both on the gun's block or swing);
  the log says what was deflected and how.
- Keys: `vr.deflect` (default `false`; VR Setup > HANDS AND WEAPONS > FISTS
  AND GRABBING > DEFLECT SHOTS), `vr.deflect_strength` (0.5 to 1.5, default
  `1.0`: moistman42069's DEFLECT FORCE), `vr.deflect_assist` (metres added
  round the gun and the fist, 0 to 0.1, default `0.03`: DEFLECT AID).
- Where: the first player, on foot, alive, the controllers aiming, in a game
  of this computer alone (never online, split screen or with bots).
- From moistman42069's `vr_projectile_parry.c` (Test72): the kinds and what
  deflects each, the gun's capsule, the block's mirror and what it keeps.
  Not carried over: its highlight and armour sound at the contact, and its
  co-op host's deflection.

### Weapon pull, prop throw and hand swap

`port/linux/game/vr_grab.c` (OpenH1's grab, extended), its hands from
`vr_fists.c`'s tick; the grips' sharing in `port/linux/src/vr.c`. All for
the hand without the weapon.

- Weapon pull: reach the hand out (40 cm from your eyes or more) and point
  it at a weapon lying within `vr.weapon_pull_range` (within 20 degrees of
  where it points, in sight; it lights up), grip (it lights up fully), and flick the hand back toward
  you or up: the weapon flies to the hand in an arc in about half a second.
  Still gripping as it arrives, it is picked up as the right hand's grab
  picks one up (the game's pick-up, as X held: in hand, or swapped for the
  one held); open, it drops at your feet. One like a weapon you carry is
  not offered by the game: it drops.
- Prop throw: grip at a loose weapon or piece of equipment (within 15 cm
  of the hand; it lights up) to hold it, turned as the hand points; let go
  to throw it at the hand's speed (its fastest of the last few ticks) times
  `vr.prop_throw_strength`, at most 24 m/s, as the game drops a weapon (your
  body passed through, kept inside the level). The weapon hand's grab takes
  the one held, as ever.
- Hand swap: palms together (within 10 cm), the weapon's grip open, and the
  other hand's grip takes the weapon: everything of the weapon's hand
  (trigger, aim, melee swing, holsters, pouches, the wrist HUD's side)
  moves to that hand: the swap sets `vr.dominant_hand` to that hand, for
  now and in `config.toml`, as VR Setup's DOMINANT HAND does, so the menu
  and the hands never disagree; it stays so (next start too) until you pass
  it back or choose the hand in VR Setup. It works from either hand, and
  back. The sticks stay as they were: with `vr.swap_sticks = "auto"` (as the
  hand) the swap first writes it as what it does then (`"no"` or `"yes"`).
  Both grips are nothing until both are let go. The HUD says which hand the
  weapon is in.
- The grip goes to the pull or the prop only while the hand points at a
  weapon to pull or is at a thing to hold; a pouch's magazine comes first,
  and the grenade (`vr.grenade_throw`) and the foregrip otherwise, as ever.
- Keys: `vr.weapon_pull` (default `false`), `vr.weapon_pull_range` (metres,
  1 to 5, default `3`, moistman42069's), `vr.prop_throw` (default `false`),
  `vr.prop_throw_strength` (0.5 to 3, default `2`, moistman42069's OBJECT
  THROW), `vr.hand_swap` (default `false`).
- Input: the grip of the hand without the weapon; no new binding.
- Where: on foot, the controllers aiming, in a game of this computer alone
  (never online, split screen or with bots), the hand swap's gesture too.
- Not carried over: moistman42069's scenery props (a collision solver of
  their own), lifting vehicles and grabbing bodies, PULL STYLE GRIP and
  PULL GLOW's outline (the game's own highlight lights it instead).

### Third person on foot

On foot, the view from behind and above you, your body drawn as the game
animates it for everyone else, its weapon in its hands. Only the view
moves: you still aim with the controller from where your body's hand is
(the reticle where it points), the HUD is as ever, and you hear from your
body. The view sits back along your body's heading (the head's, which it
follows past a turn and slowly, so aiming and glancing about swing
nothing), 0.3 m above the head and 0.25 m to the weapon hand's side (its
right, or its left with `vr.dominant_hand = "left"`); your head looks and
leans about from there. A wall between brings it in at once, and it eases
back out. The first-person weapon and hands (and what they hold: a
grenade, a magazine, the holstered weapon) are not drawn. It is OpenH1's
own VR view (`port/linux/game/vr_render.c`) with the eye moved, as its
vehicle third person rides the game's chase camera; the body is the
game's (`source/render/render_objects.c` and
`source/interface/first_person_weapons.c`, marked port changes).

- Keys: `vr.third_person` (default `false`: the view you start in, and the
  state the hold leaves, see below), `vr.third_person_distance`
  (metres behind the head, 1 to 4, default `1.7`), `vr.third_person_binding`
  (`"hold"`, the default, unchanged; `"double_flick_down"`: two quick flicks
  down of the turning stick, the second within 0.35 s of the first's end, for
  a Steam Input script that holds the stick; a single flick down, or a hold,
  does nothing here; `"off"`).
- Input, `"hold"`: hold the turning stick (the right, or the left with
  `vr.swap_sticks`) pushed down for 0.8 s to switch between it and the first
  person. The hold is the switch: it does not need `vr.third_person` on in
  config.toml; it turns the view on or off whichever it was, and writes the
  new state into `vr.third_person`, so the view stays as you left it at the
  next start (the THIRD PERSON row of MOVEMENT AND COMFORT shows it). The hold counts however the push began: it begins as more down than
  sideways (a push that started on a diagonal and settled still counts) and
  goes on while the stick stays well down (down at least 0.4, sideways at most
  1.4 times the down), so a thumb that drifts does not end it unheard. The
  stick's down is no game control while the controllers aim, and ejects no
  magazine (removed on purpose). The HUD says "Third person" and
  "First person", both controllers pulse, and the log says `vr: third person
  on (the stick held down)` or `off`.
- Where: on foot, alive, not zoomed (the scopes and the smart-link are the
  first person's), not in a vehicle's seat (`vr.vehicle_view` has its own
  third person), not climbing into one, not in a cinematic or as you die; never in a multiplayer game
  (it would see round corners; the HUD says "Third person: not in
  multiplayer").
- After moistman42069's VR third person (`vr_third_person.c`,
  `third_person.c`), which also has the camera behind along the heading
  rather than the aim; its switching of the hands' features off (the head
  aiming) is not carried over: the controller aims as ever.

### Parkour: slide, wall jump, wall run

`port/linux/game/vr_parkour.c`, from `source/units/bipeds.c` (marked port
changes) as each tick's movement is made ready, and in each sub-step of
`game.sim_rate`. The game's own collision moves the body; nothing is sent.

- Slide: crouch (the left stick's click, or your head lowered with
  `vr.physical_crouch`) while sprinting (`vr.sprint_mode`; the sprint now,
  or a third of a second before), on the ground at a run or faster, and you
  slide on, crouched (the game's lower height), at the speed you ran and 15%
  more, losing speed to friction, faster down a slope, steered a little by
  the stick (pulled back, it brakes). It ends as you jump
  (the speed carried into the jump; Jump again in the air beside a wall is
  then a wall jump), leave the ground, meet a wall, slow to half a run,
  after 1.1 seconds, or, with the head, as you let the crouch go (the head
  coming up). A slide begun by the click is latched (`vr.slide_latch`,
  default `true`): the Frame's stick click is a tap, so click once and it runs its whole time with the click
  let go; click again to stop it early. The game's crouch is held for it
  (`player_control.c`'s two marked sites ask `vr_parkour_slide_active()`),
  so the body and its hitbox stay low. `vr.slide_latch = false` holds the
  click like the head: the slide ends as it is let go. A toggled sprint is only paused by the crouch, so as
  you stand it is back by itself and the next slide needs no new flick. The
  crouch is read from the click or the head (not only the game's crouch,
  which the game drops at a full stick push). Arm swing: the swing just before the duck counts.
- stdout.log: `vr: slide start (head crouch|crouch button, sprint on|by
  arms) at N m/s, the run M` (`crouch button, latched` when latched), `vr: no slide (why; speed, run)` when a crouch
  began and did not slide, `vr: slide end (why) after N s, sprint ...` (why: `its time`, `stood`
  for a held crouch, `stood early` for the second click, `jumped`, `left
  the ground`, `a wall`, `slowed`),
  `vr: wall jump [from a run] at N m/s`, `vr: wall run start [(chained)]`
  and `vr: wall run end (why)`.
- Wall jump: in the air beside a wall, press Jump again to leap off it
  where your head looks (turned off the wall at least a third of the way),
  at least 5 m/s and as fast as you were going (up to half as fast again),
  as high as a jump (more looking up), both times `vr.walljump_scale`; once
  a wall until you land. The leap is held against the air control for
  0.4 s so that the stick does not turn it back.
- Wall run: jump at a wall with the stick pushed (past 60%) along it, within
  a second of the jump (or two seconds of a wall jump, chaining wall to
  wall), and you run along it at 1.5 times the speed you came with (4 to
  9 m/s), level for 1.2 s and then easing into a fall, 2 s at most. Steer
  away from the wall to drop off it; a wall jump leaps off it.
- Keys: `vr.parkour` (default `false`), `vr.slide_momentum` (0.5 to 2,
  default `1`: a slide starts `0.15 x` this faster than you ran and lasts
  at most `0.55 + 0.55 x` this seconds), `vr.slide_latch` (default `true`:
  a click slides its whole time; `false`: held), `vr.walljump_scale` (0.5 to 1.5,
  default `1.5`, moistman42069's). Wall run's speed and time are fixed at
  its defaults.
- Input: the game's own (crouch, Jump, the stick); nothing taken.
- Where: the first player, on foot, in a game of this computer alone, as
  sprint (never online, split screen or with bots); not in a cinematic or
  where the game takes your control.
- Not carried over: the slide's blows to the AI (moistman42069's knockdowns
  and damage, which need its fist combat), and grip climbing (a free hand's
  grip on any wall pulls you up it): this port's grips already hold
  holsters, the foregrip, magazines, grenades and a vehicle's holds, and
  both together recentre.

### Bullet time

Slows the world while your head and hands keep the display's rate. The
game's clock runs slower (`source/main/main.c` scales the time it gives
`game_time_update`), so every tick and `game.sim_rate` sub-step is the same
step as ever, only fewer of them each second, and the frames between ticks
are drawn as far into the next tick as the slowed clock has run. Nothing of
it is saved: a checkpoint or a saved game knows nothing of it, and a revert
turns it off. It eases in and out over about a sixth of a second.

- Keys: `vr.bullet_time` (default `false`), `vr.bullet_time_scale` (the
  world's speed, 0.2 to 0.8, default `0.4`), `vr.bullet_time_binding`
  (`"flick_down"`, the default; `"click_hold"`; `"stick_click"`;
  `"double_flick_down"`; `"double_flick"`; `"hold"`; `"off"`).
- Input, `"flick_down"` (the default): flick the turning stick (the right, or
  the left with `vr.swap_sticks`) down and let go before 0.8 s, and bullet
  time toggles, on or off alike. It is told as the stick is let go, so a push
  held to 0.8 s is not one: that is the third person's hold, never bullet
  time's. Bullet time rests for half a second after a toggle (a flick in that
  time is nothing, logged `bullet time is resting`). A push begins only when
  it is well down: down at least 0.6 and at least 1.5 times the sideways push
  (within about 34 degrees of straight down), so that a diagonal push of
  looking around never begins one; it is kept while down is at least 0.4
  with the sideways push at most 1.4 times the down, and the snap or smooth
  turn is off while the stick is in the cone. Pushes passed over are logged
  as `vr: stick down: held 0.15 s -> nothing (diagonal; sideways at most 0.69,
  down at least 0.66)`; a flick that toggled as `vr: stick down: held 0.12 s
  -> flick (bullet time on; ...)`. A hold that drifted out of the cone but is
  still held down when it ends is no flick (it may be the third person's
  hold). The stick's click is the game's zoom always, in every state,
  bullet time on or off: it never toggles bullet time. A flick up is sprint's
  and a hold down is the third person's, as in every binding, and nothing
  ejects a magazine.
- Input, `"click_hold"` (not the default; for a click that carries bullet time
  too): the turning stick's click (the right
  stick, or the left with `vr.swap_sticks`) is both the zoom and bullet
  time's. A short press, let go before 0.4 s (`CLICK_HOLD_SECONDS` in
  `port/linux/src/vr_stick_gesture.h`), is the zoom: the game is given one
  press of the click as you let go, so the zoom steps through its levels
  exactly as the flat game's does. A press held to 0.4 s toggles bullet time,
  on or off alike, once, at the moment the threshold is reached (the HUD says
  "Bullet time" or "Bullet time off"); that press then does nothing more, so
  no zoom comes as you let go. A short press zooms in bullet time as well:
  the zoom does not depend on bullet time being on or off. Bullet time rests
  for half a second after a toggle (a hold in that time is no toggle, but a
  short press in that time still zooms). This is only in the first person on
  foot with the controllers aiming, in a game where bullet time works and
  `vr.bullet_time` is on. Otherwise (bullet time off, the third person, a
  vehicle, the menus, `vr.aim = "gamepad"`, online, split screen, bots, a
  film) the click goes to the game live, with no delay. Each click in that
  state is logged as `vr: stick click: held 0.12 s -> zoom` or `vr: stick
  click: held 0.40 s -> bullet time`. A hold of the click may trigger a Steam
  Input script that is bound to it: use `"flick_down"` then.
- Input, `"stick_click"` (not the default: it takes the zoom; for players who find the flicks fiddly or too easy to do by accident, and for players with `vr.scope_view = "eye"`,
  where the scope on the eye makes the zoom redundant): pressing in the
  turning stick toggles bullet time at once, on or off alike, and rests for
  half a second after a toggle. The click is the game's zoom otherwise, as in
  `"click_hold"` (the third person, a vehicle, the menus, `vr.aim =
  "gamepad"`, where the game does not allow bullet time). In the first person
  on foot with the controllers aiming with `vr.scope_view = "smartlink"` the
  click's smart-link window is given up there: use `"flick_down"` or
  `"click_hold"` to have it back. The press is taken by bullet time at once (the zoom never sees it),
  logged as `vr: bullet time on (the stick pressed)`. A flick up is sprint's, the two independent, and a hold down is
  the third person's; a flick down does nothing here, logged as
  `vr: stick down: held 0.12 s -> nothing (...)`. The same cone as
  `"flick_down"`'s begins sprint's flick up.
- Input, `"double_flick_down"` (not the default): two
  quick flicks DOWN of the turning stick, each let go within 0.45 s, the second begun
  within 0.35 s of the first's end, toggle bullet time, on or off alike. One
  flick down on its own does nothing, and
  neither does a slower push. A hold down of 0.8 s is the third person's, and
  a push the third person took is no flick. The snap or smooth turn is off
  while the stick is in the cone. With `vr.third_person_binding =
  "double_flick_down"` the down is the third person's and bullet time works
  as `"double_flick"`.
- Input, `"double_flick"` (a hold of 0.8 s conflicts with a Steam
  Input script that holds the stick for a second; the stick's down ejects
  nothing):
  two quick flicks up of the turning stick (the right, or the left with
  `vr.swap_sticks`), the second beginning within 0.35 s of the first's end.
  The first flick toggles sprint at once as ever (no added latency); the
  second undoes that toggle (sprint is back as it was, the HUD may say
  "Sprint" and "Sprint off" in between: a sprint blip of 0.3 s, which a slide
  begun then may read as a sprint within its last third of a second) and
  toggles bullet time ("Bullet time", "Bullet time off"), on or off alike.
  Sprint and bullet time are independent: a single flick toggles sprint
  whether bullet time is on or not, and only the double flick toggles bullet
  time (nothing else ends it but a cinematic, death, a revert, the
  offline-only rule and the setting). A push held 0.8 s does nothing: its
  flick (sprint) is undone at the hold, so a script's one-second hold
  neither sprints nor slows time. (With `vr.bullet_time` off the same holds still
  undo their flick.) `"hold"`: hold the stick up for 0.8 s to toggle bullet
  time, on or off alike; a flick toggles sprint, bullet time on or off (with
  bullet time enabled it waits for the stick's release). `"off"`: bullet time never
  from the stick (flicks sprint; holds do nothing). "Up" is the same cone as the flick down's (`vr_stick_gesture.h`): the
  push begins past 0.6 and at least 1.5 times as far up as sideways (within
  about 34 degrees of straight up), and is kept while past 0.4 and within 54
  degrees; a thumb's drift, or a dip out of the
  cone shorter than 0.15 s, or a game frame or two that did not say you are
  on foot (0.3 s), does not end the push. The snap or smooth turn is off
  while the stick is in the cone. Each push is logged once when it is over
  (stdout.log): `vr: stick up: held 0.93 s -> hold (bullet time on; sideways
  at most 0.41, up at least 0.62)`, or `flick`, or `nothing (spent, off foot;
  menus ...)`. The player's own body is of the world and slows with it (the run at
  40%, jumps floating). The stick's up is no game control
  while the controllers aim (OpenH1 sends the right stick to the game only
  in the menus, cinematics and with `vr.aim = "gamepad"`), so no binding is
  taken from anything. On foot, with the controllers aiming.
- Where: a game of this computer alone (the campaign). Never online, in split
  screen or with bots (network games, which every machine must step alike);
  the HUD says "Bullet time: offline only" there. It ends in a cinematic, at
  death and where the game takes your control.
- The HUD says "Bullet time" and "Bullet time off"; both controllers pulse.
- With sprint: the two multiply. Sprint runs the player faster per game tick
  (`vr.sprint_speed`) and bullet time makes fewer ticks a second, so sprint
  x2 in a world at 0.4 runs you at 0.8 of a normal run in real time, twice
  as fast relative to the slowed world: the world is slow and you feel fast.
- Limitation: the sounds keep their pitch and speed (the mixer plays each
  voice at its own rate), so a slowed world sounds as fast as ever.

### Reload by hand: the eject

`vr.manual_reload` (on by default; `port/linux/README.md`, "Reloading by
hand") ejects the magazine by the left hand taking another magazine from the
pouch at the left hip (grip squeezed there; the rocket launcher's tubes from
behind the left shoulder), which ejects the one in the weapon as the new one
is taken. There is no other hand gesture: pulling the magazine out of the
weapon with the free hand is not one. X reloads as ever, without the hand's
work. The turning stick pushed down ejects no magazine (OpenH1's
stick eject is removed on purpose: it left the HUD showing rounds while the
gun could not fire); a flick down is bullet time's
(`vr.bullet_time_binding`, once bullet time is on in VR Setup) or nothing.

### Sprint

Runs faster than the game's run, on foot and standing (not crouched), forward
or on a diagonal (not backing, and not with the stick pushed mostly
sideways: past 0.6), accelerating faster with it. The view's field is
unchanged. `source/units/bipeds.c` multiplies the tick's speeds for the first
local player (`vr_sprint_speed_scale`).

- Keys: `vr.sprint_mode` (`"off"`, the default; `"toggle"`;
  `"arm_swing"`), `vr.sprint_speed` (times the run, 1.1 to 2, default `1.5`).
- `"toggle"`: flick the turning stick up to sprint, and again to stop, with
  bullet time on or off. The toggle comes at once as you push; the same push
  held 0.8 s takes it back. Only with `vr.bullet_time_binding = "hold"` and
  bullet time on does the flick wait for the stick's release (let go within
  0.8 s), the hold being bullet time's. With bullet time
  enabled and `vr.bullet_time_binding = "double_flick"`, two quick
  flicks up toggle bullet time instead of sprint twice (the second undoes the
  first's toggle); with the default `"flick_down"` (or `"click_hold"`, `"stick_click"` or `"double_flick_down"`)
  a flick up is sprint's alone and bullet time is on the stick's down (or, with another binding, the click). The two multiply (bullet time's entry). The sprint stays on as you stop or crouch (a crouch pauses it:
  `bipeds.c` sprints standing), and ends by itself only off foot (a vehicle,
  death; half a second of it, the menus aside). The HUD says "Sprint" and
  "Sprint off" at every change; the controller of the hand without the
  weapon pulses. The gesture is
  `port/linux/src/vr_stick_gesture.h` (`stick_gesture_update`).
- stdout.log: `vr: sprint on/off (why)` at each change, and from `bipeds.c`
  once for each toggle (the first tick standing after the HUD says it, not
  for every crossing of the scale) `vr: sprint x1.50: forward speed 2.250 ->
  3.375 world units/s (6.86 -> 10.29 m/s), acceleration ... (full speed in
  ... s)`: the run's speed and acceleration before and after the scale (the
  time to full speed stays the same).
- `"arm_swing"`: swing both arms up and down as you run; the faster the
  slower arm moves (from 0.6 m/s, full at 1.5 m/s) the faster you go, up to
  `vr.sprint_speed`. With the left stick let go the swing walks you forward
  along your aim.
- Where: a game of this computer alone, as bullet time.

### Comfort vignette for moving and turning

OpenH1's comfort vignette dimmed the edges of the view only in vehicles
(handlebars' and wheels' turns, speeding up and braking, a seat's ride).
`"always"` also dims them as the left stick moves you on foot (more while
sprinting), as the turning stick turns you smoothly, and for a moment at each
snap turn.

- Keys: `vr.vignette` (`"vehicle"`, the default and OpenH1's behaviour;
  `"always"`; `"off"`), `vr.vignette_strength` (0.25 to 1.5, default `1.0`:
  how much of the edges, and how dark). `vr.comfort_vignette = false`, the
  older switch, still turns it off.
- Input: none.

### Hands keep their angle on a vehicle's controls

OpenH1 draws a hand that grips a vehicle's control (the Warthog's wheel, the
Ghost's handlebars, a turret's handles) in one fixed pose on its handle,
however the hand was turned as it took hold. Now the hand keeps the angle it
took hold at: on the first frame of the grip its turn is kept in the
control's own axes (along the control, to its left, up), and from then on it
is drawn turned with the control, so a hand on the Warthog's rim turns as the
wheel turns and a hand on a turret's handles turns as the turret does. It
stays on the handle, as before; letting go of the grip lets the hand go back
to the controller, and the next grip keeps its own angle.

- Key: `vr.vehicle_grip_angle` (default `true`; `false`, OpenH1's fixed pose).
  No menu row.
- After moistman42069's HAND LOCK (`vr.vehicle_hand_lock`,
  `vr_vehicle_handles_hand_turn`). How: `port/linux/src/vr.c`,
  `held_hand_axes`.

### Smooth turning in a vehicle's seat

With snap turning on foot (`vr.turn = "snap"`, the default), the turning
stick turns you smoothly while you sit in a vehicle, at
`vr.smooth_turn_speed`, wherever it turns you there: the Scorpion (its
driver and its riders), the Shade, a Ghost or Warthog steered by `"look"`,
and every seat with `vr.vehicle_view = "third_person"`. In the seats whose
view turns with the vehicle (`port/linux/game/vr_vehicle.c`: the Ghost's
handlebars, the Warthog's wheel, its passenger's and gunner's seats, the
Banshee) the stick turns nothing, as before. Out of the seat the stick keeps
turning smoothly until it is back in the middle (below 0.3, where a snap's
latch lets go), so a stick held as you get out does not snap you round; the
next push snaps.

- Key: `vr.seat_smooth_turn` (default `true`; `false`, OpenH1's behaviour:
  the seat snaps as on foot). With `vr.turn = "smooth"` it changes nothing.
  VR Setup > MOVEMENT AND COMFORT > GESTURES... > SMOOTH TURN IN SEATS (the
  MOVEMENT AND COMFORT page has no room left).
- After moistman42069's VEHICLE TURN (`vr.vehicle_smooth_turn`). How:
  `port/linux/src/vr.c`, `turn_smoothly` (in `input_update`); the game tells
  `halo_vr_seated` each frame the first player sits in any seat
  (`port/linux/game/vr_render.c`).

### Grenade size in the hand

From the grip taking a grenade until it is thrown (`vr.grenade_throw`), the
left hand holds the current type's grenade. OpenH1 drew it at 0.6 of the
game's size, so it grew as it left the hand. It is now drawn at the size it
is thrown at by default, scaled about its own centre, and held in the palm:
its centre 3 cm forward of the grip (under the knuckles), 1 cm down, and
toward the palm by 1 cm plus its radius at its size (2 to 5 cm), so its side
rests in the palm and the half-closed fingers curl round it instead of the
hand burying it. The thrown grenade starts with its centre where the held
one's was; it is otherwise unchanged. As in moistman42069's mod (GRENADE
SIZE, `vr.grenade_scale`, and its palm offset).

- Key: `vr.grenade_scale` (`HALO_VR_GRENADE_SCALE`; 0.5 to 1.5, default
  `1.0`: the grenade as thrown; `0.6` is OpenH1's). No menu row: set it in
  `config.toml`.
- Code: `vr_grenade_draw`, `port/linux/game/vr_grenade.c`.

### Wrist HUD and HUD modes

`vr.hud_mode` says where the HUD's corners are: the shields and health, the
weapon's ammunition and grenades, and the motion tracker. `"wrist"` puts them
on a small panel on the back of your other hand's wrist (the left, or the
right with `vr.dominant_hand = "left"`), read as a watch is: it fades in as
you turn the back of the wrist toward your face and out as you turn it away,
and it stays away while that hand holds the long gun's foregrip. `"hidden"`
shows no corners at all. The rest of the HUD (the reticle, the messages, the
waypoints and the players' names) stays on the visor in every mode.

It uses OpenH1's own HUD panels (`port/linux/src/vr_visor.c`, the per-group
images that `vr.hud_depth` draws at their own depths): with the wrist HUD the
three corner panels are composed as their own OpenXR quad layers on the
wrist, in the play space, over the HUD's layer, rather than on the visor.
Nothing is drawn into the eyes' images. Each corner's panel shows only the
part of the 640x480 HUD its elements fill, laid out as moistman42069's panel
is: the shields across the top, the tracker under them on the left and the
ammunition beside it. On the wrist they are drawn plain, without the visor's
glass, glow and reaction to the world (`port/linux/vulkan/host_vulkan_vr.c`).

- Keys: `vr.hud_mode` (`"visor"`, the default and OpenH1's behaviour;
  `"wrist"`; `"hidden"`), `vr.wrist_hud_scale` (0.5 to 2, default `1`: 11 cm
  across), `vr.wrist_hud_offset_along`, `vr.wrist_hud_offset_across`,
  `vr.wrist_hud_offset_out` (metres from its place, -0.2 to 0.2, default
  `0`: along the forearm toward the elbow, across toward the thumb, and up
  off the wrist). VR Setup > HUD... (**HUD STYLE**) and WRIST HUD...
- Where: on foot, with `vr.hud = "visor"` (the default; `"flat"` keeps the
  whole HUD on its flat screen). In a vehicle's seat, with the wrist
  untracked, and in the menus the corners go back to the visor. It works at
  `vr.hud_depth` 0 as well (the corners are then on the visor at the HUD's
  distance when not on the wrist). The HUD's layer is placed in the play
  space while the wrist HUD is on (otherwise it is locked to the view space at
  `vr.hud_lag` 0).
- Its place and its test of facing the head come from moistman42069's
  (`vr_frame.c`, `place_wrist`: 10 cm behind the grip along the arm, 4.5 cm
  out of the back of the wrist, shown while the way out of the wrist is
  within about 63 degrees of the way to the head, a cosine of 0.45). The fade
  (a 0.06 s time constant) is OpenFrame's; theirs shows and hides at once.
  Their crops of the HUD are kept, a little wider (each group's image holds
  its own elements alone). Their dark backing behind the panel is not
  carried over.
- Not carried over: moistman42069's HUD head tap (the weapon hand held by
  the temple hides the HUD) and the menus' placement (`vr.menu_anchor`
  head, world, follow). A lag for the HUD following the head needs nothing
  new: OpenH1 has `vr.hud_lag`.

### Your body's shadow

OpenH1 draws your body under you in the headset (`display.first_person_legs`,
on in the VR build) without its head and arms, and casts no shadow of it.
With `vr.body_shadow` your body casts its shadow, whole, as it stands under
your head: upright, turned to your body's heading, its head turned as the
headset is, and its own arms (the Master Chief's, not the VR mode's drawn
arms) reaching where your controllers hold the wrists, the elbows bent down
and out and a little back. Wave a hand and its shadow waves; look about and
the helmet's shadow turns.

- Key: `vr.body_shadow` (`HALO_VR_BODY_SHADOW`, default `true`; `false`: no
  body shadow in the headset, as OpenH1 had it). Needs
  `display.first_person_legs` and the game's object shadows.
- Where: on foot. In a seat, none. The weapon in hand casts none. An arm no
  controller places (the left with `vr.hands = "game"`, both with
  `vr.aim = "gamepad"`) keeps the game's pose. Not in a cinematic.
- How: `port/linux/game/first_person_legs.c`
  (`first_person_legs_shadow_node_matrices`, `first_person_legs_vr_shadow_pose`:
  the drawn body's placement, `first_person_legs_vr_stand`, then the head
  turned and each arm solved as two bones by the law of cosines, as
  `vr_hands.c`'s arms are), the wrists and the head from
  `port/linux/game/vr_render.c` (`vr_render_body_reach`: 7.5 cm behind each
  controller's grip, along its pointing), and the shadow's sphere widened to
  reach the hands (`first_person_legs_shadow_radius`, from
  `source/render/render_objects.c`'s `render_object_shadow_begin`, a marked
  port change). The idea, the 7.5 cm and the widened sphere are
  moistman42069's (`vr_publish_body`, `vr_body_arms_to_hands`,
  `vr_render_body_shadow_radius`); the code is written again on OpenH1's
  body.
- Cost: nothing while the object shadows are off (the pose is made only in
  their pass) or `vr.body_shadow` is off. On, one more caster in the shadow
  atlas (the body's skinned mesh drawn once into it) and its receivers drawn
  once in the eyes' pass, as every other unit's shadow is; a pose of at most
  64 joints made twice a frame on the CPU. The wider sphere spreads the
  body's shadow over more of the atlas's region (a little softer) and draws
  its receivers over a larger area.

### Blood layers

In a long fight the game lays splat after splat of blood on the same patch
of floor or wall, each one blended over the ones before it: past a few
layers the patch is no redder, but every layer more is its pixels drawn
again, in both eyes. With `game.blood_layers` a new splat of blood is not
laid where that many splats of blood, not yet faded, already lie within its
radius. It is HaloFreak95's (Test72), as moistman42069's fork carries it,
with 6 on the Quest; rewritten for OpenFrame's decals
(`source/effects/decals.c`, `decal_blood_layers_full`).

- Key: `game.blood_layers` (default `6` in OpenFrame; `0`: every splat, as
  the game lays them). Not in VR Setup.
- What counts: splats of blood in the new splat's layer of the cluster it
  lands in, whose middles are within the new splat's largest radius and
  that have faded less than half way. The map's own (permanent) decals never
  count, and bullet holes, scorches and the rest are never left out. A
  decal is blood by its tag's name (`effects\decals\blood splats\...`):
  no field of the tag says so.
- Where: everywhere. Decals are only drawn, on each machine's own seed, so
  nothing of the game's or of a network game changes.
- Not yet tried in the headset: whether 6 hides no visible blood, and what
  it saves in a long fight, are to be measured on the Frame.

### Waiting for SteamVR and the headset

OpenH1 asks the OpenXR runtime for its instance and headset once, as the
game starts. On the Frame that fails when SteamVR is still starting or the
headset is asleep, and the game then played flat in a window that cannot be
seen in the headset. Now, before its window is made, the game asks again
once a second while the runtime says it is not ready (`xrCreateInstance` or
`xrGetSystem` answering `XR_ERROR_RUNTIME_UNAVAILABLE`,
`XR_ERROR_RUNTIME_FAILURE`, `XR_ERROR_FORM_FACTOR_UNAVAILABLE` or
`XR_ERROR_INSTANCE_LOST`), for up to `vr.runtime_wait` seconds. Each reason
is logged once (stdout.log: `vr: waiting up to 60 s for SteamVR and the
headset`, then the call and its result). An instance the runtime made is
kept while only the headset is missing (the spec lets `xrGetSystem` be asked
again), and made again otherwise.

- Still not ready after the wait: under gamescope (the Frame) the game quits,
  its log saying why; on a computer's desktop it plays flat in its window,
  as before. A computer with no OpenXR runtime at all is not waited for.
- Steam's Exit game (SIGTERM) or Ctrl+C ends the game while it waits. Nothing
  is drawn and no session exists yet, so SteamVR has nothing to see hang.
- Key: `vr.runtime_wait` (`HALO_VR_RUNTIME_WAIT`; whole seconds, default
  `60`; `0` waits for nothing, as OpenH1).
- From moistman42069's mod (`host_xr.c`, a minute of tries a second apart,
  then quitting), which carries astromaddie's HaloCE-VR's; rewritten for
  OpenH1's host (`host_vr_runtime_ready`, `port/linux/host/host_vr.c`;
  `platform_vr_runtime_wait`, `port/linux/src/sdl_platform.c`).

## Recentring and the Pillar of Autumn tutorial

These keep the player's eye in the cryo tube, let the tutorial go on as the
head looks about, and put each menu in front of you. Unlike the features
above, `vr.auto_recentre` is on by default.

- SteamVR's own recentre (its dashboard's, or the system button's) moves
  the play space; the game recentres with it (the runtime's
  `XR_TYPE_EVENT_DATA_REFERENCE_SPACE_CHANGE_PENDING`), so the eye stays at
  the player's and the menus stay in front of you.
- `vr.auto_recentre` (default `true`): the game recentres (as both grips
  do) on the first frame drawn of each level start: a map loaded (a new
  game, CONTINUE, the next mission), a mission restarted or a checkpoint
  gone back to (the game's time going back). That is the frame the
  loading picture fades into the level, not the start of the load, so the
  head has not moved while the pipelines are made (`port/linux/game/vr_render.c`,
  `level_start_check`). It also recentres as play comes back after a
  cinematic or the scripts letting go of the aim (half a second or more;
  held back while the loading picture is up), and places each menu in
  front of where you look as it opens (VR Setup > PLAYER... > AUTO
  RECENTRE). It never fights your own recentre: none of its own within 5 s
  of one by hand (both grips, a gamepad's Back, SteamVR's), and with a stick
  pushed it waits up to 2 s for it to be let go, then gives up. `false`:
  only both grips held (or a gamepad's Back), SteamVR's recentre and the
  headset going on recentre, and the menus are where the last recentre put
  them, as OpenH1 had it.
- `vr.held_lean` (default `0.15` metres): while the scripts hold the
  player still (the cryo tube, scripted seats, a cutscene's hand-off: the
  player's input off), and for the first 2 s of a level start (before its
  recentre has landed), the head moves the view at most this far from where
  it was recentred, in any direction (up and down too; standing, from the
  head's height at the recentre). `10` lets it go as far as the head does
  (VR Setup > PLAYER... > HELD LEAN).
- The log (`stdout.log`) says where the head was each time: `vr: head
  offset: F L U m (yaw D°) at level start (a map loaded)` and `... at
  recentre (both grips held)` (metres forward, left and up of the recentred
  head, before the recentre; the yaw it had turned), then `vr: recentred
  (seated)`. A recentre skipped says why (`vr: level start: no recentre
  (recentred by hand 1.2 s before)`).
- The scripts' gaze tests (`unit_can_see_object`, `objects_can_see_flag`:
  the tutorial's lights) pass when the head looks at the thing, as well as
  when the player's facing (the controller, with `vr.aim = "controller"`)
  does; and the look tests (`player_action_test_look_relative_*`: look up,
  down, left, right) count the head's turn and the VR aim's, about 5
  degrees each time, as well as the stick's. HaloCE-DecompRemix-VR does the
  same with its head (`vr_head_look_actions`, `vr_script_can_see_point`);
  this is written for OpenH1's VR mode, not ported.

## HUD placement

With a glasses spacer the Frame's comfortable view is narrower, and the
visor HUD's corners (the ammunition and grenades at the top left, the motion
tracker at the bottom left) were partly past its edge. These keys bring the
corners in, move or resize each one (VR Setup > HUD... > **HUD
LAYOUT...**). Every row is a slider (its number beside it is a percent:
+5% is a key of 0.05; left and right step it by 1%, a click or drag on the
track sets it, A or a click on the number types one) and defaults to the Frame's
layout (below; sizes 100%): OpenH1's corners sit too far out in the Frame's view.
Shipped defaults: HUD INSET 5%, AMMO LEFT/RIGHT +20% and UP/DOWN -10%, SHIELDS
LEFT/RIGHT -8% and UP/DOWN -10%, TRACKER LEFT/RIGHT +10% and UP/DOWN 0%
(`vr.hud_inset = 0.05`, `vr.hud_weapon_x = 0.2`, `vr.hud_weapon_y = -0.1`,
`vr.hud_status_x = -0.08`, `vr.hud_status_y = -0.1`, `vr.hud_tracker_x = 0.1`,
`vr.hud_tracker_y = 0`); set them all to 0 for the corners where OpenH1 puts them.

| Key (`HALO_*` variable) | VR Setup row | Range | What |
| --- | --- | --- | --- |
| `vr.hud_inset` (`HALO_VR_HUD_INSET`) | HUD INSET | 0 to 0.5 (0% to 50%; default 0.05) | Every corner turned in toward the middle of your view by that fraction of its angle from it |
| `vr.hud_offset_x`, `_y` (`HALO_VR_HUD_OFFSET_X`, `_Y`) | ALL LEFT/RIGHT, ALL UP/DOWN | -0.5 to 0.5 (-50% to +50%) | The three corners moved together, right and up (less than 0: left, down), in fractions of the HUD's width and height |
| `vr.hud_scale` (`HALO_VR_HUD_SCALE`) | ALL SIZE | 0.5 to 1.5 (50% to 150%) | The corners' size, each about its outer corner |
| `vr.hud_weapon_x`, `_y`, `_scale` (`HALO_VR_HUD_WEAPON_X`, ...) | AMMO LEFT/RIGHT, UP/DOWN, SIZE | -0.5 to 0.5; 0.5 to 1.5 (-50% to +50%; 50% to 150%) | The ammunition and grenades (top left) alone |
| `vr.hud_status_x`, `_y`, `_scale` (`HALO_VR_HUD_STATUS_X`, ...) | SHIELDS LEFT/RIGHT, UP/DOWN, SIZE | the same | The shields and health (top right) alone |
| `vr.hud_tracker_x`, `_y`, `_scale` (`HALO_VR_HUD_TRACKER_X`, ...) | TRACKER LEFT/RIGHT, UP/DOWN, SIZE | the same | The motion tracker (bottom left) alone |

- Order: each corner's own move first, then the inset (which scales that
  move too), then the move of all three; sizes multiply (`vr.hud_scale`
  times the corner's own). The inset alone, or each corner's own move
  alone, is enough; they add up if both are set.
- Moves are angles: 10% of the width is 6 degrees at `vr.hud_size` 60, the
  same at any `vr.hud_distance`. Sizes grow or shrink each corner about its
  outer corner (where the game anchors its elements), so they stay put.
- The reticle and the messages (the HUD's middle group, on the HUD's own
  layer) and the waypoints and players' names stay where they are; the
  messages cannot be moved alone (they share the reticle's image). So do
  the visor's curve, glass and glow, each panel's depth (`vr.hud_depth_*`)
  and wrap (`vr.hud_wrap`). With `vr.hud_mode = "wrist"` the corners on the
  wrist are not moved (they are where they go back to the visor, as in a
  vehicle's seat). With `vr.hud = "flat"` none of this applies.
- Live: every value is read again as it changes (no restart), and the
  corners are at their new place the moment the page's OK writes them (a
  slider's change is kept like a spinner's: Cancel or B forgets it). The
  keys before the sliders (2026-10-28) went -0.3 to 0.3 in spinner steps;
  a `config.toml` value outside the new ranges is clamped. While a menu
  is open OpenH1 shows no corner panels (`vr_visor_panels` gives none with
  the menus up), so they cannot be watched moving from the menu itself.
- How: `port/linux/src/vr_visor.c`, `panel_placement`: each corner's quad
  layer is turned about the middle of the head (across about the HUD's up,
  then up about its own across), so it still faces the eyes, upright, its
  image as ever, and scaled about its outer corner. At `vr.hud_depth` 0 the
  corners are drawn on panels of their own (at the HUD's distance) while
  they are moved, as the wrist HUD has them.
- `docs/steam-frame-defaults.md` has suggested values for a Frame with a
  spacer (`vr.hud_inset` 15% to 25%, or the ammo's and tracker's own moves).

## Left-handed

Set VR Setup > PLAYER... > DOMINANT HAND to LEFT
(`vr.dominant_hand = "left"`). OpenH1 swaps the two controllers as their
input comes in (`port/linux/src/vr.c`, `hands_assign_views` and
`hands_assign_input`): from there on everything that says "the weapon's
hand" is the left controller and "the other hand" the right one, so every
feature below follows without a check of its own. `vr.swap_sticks`
(SWAP STICKS, default AS THE HAND) then swaps the sticks too: the right
stick moves, the left turns; NO keeps them where they are. Not with
`vr.aim = "gamepad"`. The buttons stay where they are on the controllers
(A, B, X, Y and Menu on the right, the d-pad and View on the left), as the
game's prompts name them.

How each feature behaves, left-handed:

- Weapon, aim, trigger, melee swing (`vr.melee_gesture`), scopes'
  smart-link zoom: the left hand; the weapon and the hands drawn mirrored.
- Foregrip (`vr.two_handed`), magazines (`vr.manual_reload`) and the hand
  grenade (`vr.grenade_throw`): the right hand. The grenade's prompt says
  "Right Hand Throw".
- Holsters (`vr.holsters`): over the left shoulder and at the left hip; the
  magazines' pouches at the right hip (and the right shoulder).
- Turning stick: whichever stick turns you (the left with SWAP STICKS as
  the hand or YES; the right with NO). Sprint's flick up, the third person's
  hold down, bullet time's flick down and the click are all on it: the click is
  the zoom (smart-link or a raised scope) in every state, in bullet time as
  well (with `"click_hold"` or `"stick_click"` it is bullet time's too).
- Third person on foot: the view sits over the left shoulder instead of
  the right.
- Wrist HUD (`vr.hud_mode = "wrist"`): on the right wrist, read the same
  way up (its top toward the little finger, the shields across the top).
- Fists (`vr.fists`): both hands punch, as for a right-hander: the free
  (right) hand always, the left (weapon) hand while it holds no weapon;
  either hand parries, the right not while it holds the foregrip.
- Weapon pull and prop throw: the free (right) hand.
- Hand swap (`vr.hand_swap`): from a left-handed start, palms together and
  the right grip takes the weapon; DOMINANT HAND becomes RIGHT. Again with
  the left grip, and it is LEFT again. The sticks do not move.
- Parkour: the game's own crouch, jump and moving stick; no hand.
- Vehicles: each hand takes the handle on its own side, as ever.
- HUD messages: "Weapon in the left hand" / "Weapon in the right hand"
  after a hand swap.
