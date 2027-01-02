# Tidefall on Apple Silicon

The game is written in Blood. It compiles the Vloodx source from the same checkout, the Tidefall controller and the desktop client into one local executable. Blood calls AppKit, Metal, QuartzCore and GameController directly. No Python, pygame, browser, external shader or downloaded art runs in this app. The launcher and build helper are shell scripts.

From examples/voxel-sandbox with Xcode command line tools and [Blood 0.0.30](https://github.com/anomalyco/blood/releases/tag/v0.0.30) on PATH, run

```sh
./desktop/build.sh
./Tidefall.command
```

Alternatively set BLOOD to an absolute compiler path. Rebuild after source changes. The temporary multi-package workspace uses its own lockfile and removes the two member toolchain declarations and the controller’s C export annotations in staging only. The engine repository and reference ABI stay on their existing pin. The bundle is CPU-native and ad-hoc signed for local play. It is not notarized for distribution. Metal is required. Errors do not switch to the reference host.

## Continuous-water trial (opt-in)

After building, launch the native binary directly on Apple Silicon to try the bounded continuous-liquid model:

```sh
TIDEFALL_CONTINUOUS_WATER=1 ./dist/Tidefall.app/Contents/MacOS/Tidefall
```

This starts a new world with the native particle basin and physical contact-limited soil wetting. G adds a coarse 125 kg source; the model tracks retained mass separately and shows wet soil. T enables the actual bounded rain source and prescribed wind. The continuous trial supports metric heat transfer, phase changes, and a live water admission across eligible adjacent resident regions. The ordinary game remains the default; arbitrary cross-region pressure, general two-way rigid/fluid coupling, and the production frame-rate target remain open. Existing saves restore their saved authority; they are not silently converted. The portable headless replay tests this path on Linux; macOS display performance has not been verified for this revision.

## The Living Isles

Open World starts one seeded Vloodx session. Load Game restores that session from
`~/.tidefall-trail-v1.save`. Escape pauses, Resume returns to play and Save Game
writes the current expedition. Saving is manual. Replaying the intro advances
no physics. Earlier trail saves retain their original terrain and edits. They
do not receive a new spring on top of player construction. Dense-map saves
are neither read nor overwritten.

| Input | Action |
| --- | --- |
| WASD, mouse, Shift | Walk, look, sprint |
| Space, Z | Jump or swim up, dive |
| Hold left, right | Mine or disturb the spring, place |
| 1–9, 0, R, E | Select material, open inventory |
| C, Q | Craft a pick from two stone and one wood, drop the selected block |
| F | Collect a complete mineral/wood fragment group in reach |
| G, H | Pour water on soil; heat exposed vegetation |
| T, Y | Toggle local rain with wind, or pulses on the spring |
| Escape | Pause or return |
| Shift-Command-3 / Shift-Command-4 | macOS screenshot (releases captured pointer without changing the view; click the game once to resume) |
| Control-Command-F / green window button (F11 when not reserved by the OS) | Toggle macOS fullscreen (use Escape to pause before clicking the window button) |

Extended controller input uses the sticks, triggers, shoulders, A to jump
or swim, X to sprint, Y to craft, B to pause, D-pad down to dive and up
to drop. Test physical hardware separately.

The seed spans 65,536 × 65,536 × 256 metres at 0.5 m per cell. A moving
2 × 2 × 4 window of 16³ chunks holds at most 65,536 resident sites.
Distant terrain is a read-only preview. Returning to visited areas uses
the journal, whose cold pages consume memory as exploration proceeds.
The native 480 × 270 visibility pass feeds a 960 × 540 logical display. The window can be resized or enter native fullscreen, with aspect-preserving letterboxing and pointer coordinates mapped back to the same game canvas. The fullscreen shortcut pauses an active expedition without changing camera or physics. Cached
pixels require an unchanged camera and world revision. Region switches
invalidate them. Surface colour can change without rerunning visibility.

## Agents (experimental)

Open Controls → Agents, pick a client, and press Enter to verify the connection. Direct launchers verify a receipt from the private Tidefall MCP tool. External pairing verifies the session peer separately. Use the arrow keys or the page controls to browse the provider catalog. In the world, press `/`, enter a request, and press Enter. Escape cancels a request or dismisses the prompt.

The local client is offline. Try `INSPECT` (or `INVENTARIO`) to read the selected material, stock and aimed surface. To let a client propose a placement, enable **Allow one block plans** in Agents, collect a block in the normal game, select it, aim at a reachable face, then type `BUILD HERE` (or `CONSTRUIR`). The review displays the actual material and target; press Y to confirm or Escape to reject. The game pauses while a request is open and rechecks the exact aim, revision, stock and collision before placing. A rejected, stale or replayed proposal cannot spend inventory. Placement uses the normal Vloodx transaction and survives a manual Save Game / Load Game.

No client receives a world pointer, save file, coordinates to mutate, arbitrary shell command or write capability. The MCP peer exposes one snapshot and two operations: `inspect` and `place` (proposal only). Each direct turn has fresh receipts, at most four tool calls, a 64 KiB output ceiling and a deadline; cancellation closes the private process and pipe. Disconnect or switch clients to discard all permissions. Loading another save also disconnects. Repeat the same approval process to construct larger shapes, one block at a time. A native regression mines and collects three cells, then rebuilds the column from three distinct approved proposals. It checks that the occupied-cell count and inventory return exactly to their initial values and that all three cells survive reload. This is a bounded sequential construction prototype, not an unrestricted building agent or multiplayer permission system.

### Client catalog and verification

The names are mapped from the [Orca TUI registry](https://github.com/stablyai/orca/blob/f1f6358481feaa596adc281260ffdb5827276f8d/src/shared/agent-launch/catalog/tui-agent.ts). All 47 IDs in that snapshot are selectable. Three extra choices are local MCP, DeepSeek Free and NVIDIA Nemotron. Only fixed adapters may launch executables. Any nonlocal profile can pair with an independently started MCP stdio client on macOS. A profile is a label. The game checks the local peer and session code and cannot attest to a particular account or model. Some clients may lack MCP stdio support. Orca's MIT-licensed catalog and session documentation informed the design. No Orca code or runtime is bundled.


| Client | Tidefall adapter | Verified in this revision |
| --- | --- | --- |
| Local MCP | Native, offline stdio | Actual built executable handshake, permission denial and read/proposal receipts; native placement/persistence test |
| Claude Code | Existing CLI in restricted print mode, strict per-turn MCP, no built-in tools or saved session | CLI flags and native protocol; live model request blocked by account allowance |
| Codex | Ephemeral isolated CLI configuration, shell/plugins disabled, read-only sandbox | Codex CLI 0.180.0 returned the expected proposal receipt on a synthetic snapshot. Per-tool approval covers only the private snapshot/proposal tool. |
| OpenCode Free | Private XDG dirs, only Tidefall MCP, explicitly free MiMo model | Real `mcp list` connected; free model retry hit a usage limit |
| DeepSeek Free | Same OpenCode adapter, explicit `opencode/deepseek-v4.1-flash-free` model | Model ID listed by installed OpenCode; no live generation claim |
| Grok Build | Private Grok home and config, existing CLI-owned `GROK_AUTH_PATH`, limited tools | Actual isolated config reports zero hooks/plugins and one MCP server; `grok mcp list-tools tidefall` succeeds; no model call |
| Gemini | Private Gemini CLI home, empty built-in allowlist, only Tidefall MCP | Config recognized; scoped connection probe timed out, so authentication/generation not verified |
| NVIDIA Nemotron | Direct OpenCode adapter | Existing companion integration |
| 42 other Orca entries | External MCP stdio only | Shared transport tested, individual clients unverified |

### Pair an external MCP client on macOS

1. Open Controls → Agents. Choose a nonlocal profile and press **M**. Enter also starts pairing on profiles without a direct launcher. Keep the tab open. A private code appears for two minutes.
2. In a trusted client, configure a temporary stdio server named `tidefall`. Use the absolute path to `Tidefall.app/Contents/MacOS/Tidefall` as the command with no arguments. Set **only for this process** the environment variable `TIDEFALL_LINK` to the exact displayed code, including hyphens. Start the server. Avoid saved configuration files, chat, logs and screenshots for this code. Use a client with ephemeral config and disable unrelated tools. Tidefall cannot sandbox an independently launched application.
3. Check for **External peer / Model unverified**. The client should list the `tidefall` tool. Ask it to call `{"op":"wait"}` before switching back to play. This waits up to about 25 seconds. Use `{"op":"next"}` to check immediately. Keep the stdio session alive. A client that starts a new server per call cannot continue the session.
4. Press **/** in the world, type a request and press Enter. Only an active request exposes the prompt, selected material, count, surface and placement permission. The client echoes the returned `turn` in `{"op":"inspect","turn":"…"}` or `{"op":"place","turn":"…"}`. Placement requires **P**, stock and a reachable face. **Y** confirms the preview. Escape cancels. External links do not control the companion.
5. Return to Agents and press Enter to disconnect. Switching profiles and loading also revoke access. Lost focus during gameplay cancels the prompt. Requests expire after 60 seconds. A new connection requires a new code.

The native bridge accepts one same-user Unix socket peer, with a random session code, 37-byte input frames, bounded replies and 512 MCP calls per process. It has no network listener. An external client may forward a submitted prompt and its limited snapshot to its own provider. The game stores no pairing codes in the world or save. See [external link evidence](../../../docs/evidence/tidefall-agents/link.md).

A remote verify/turn sends the typed request and the small selection/inventory snapshot to the selected CLI and may consume that account's allowance. Tidefall does not purchase credits, scrape tokens, install CLI programs or change global config. Only the explicitly named free OpenCode models are selected automatically; if a free model disappears or a CLI fails, the turn fails rather than falling back to another provider or silently spending money. The native game never uses Claude/Codex/Gemini/Grok to calculate physics.

Verify the compiled native server without a model, network call or real save:

```sh
python3 desktop/verify-agents.py dist/Tidefall.app/Contents/MacOS/Tidefall
```

Capture the real native renderer's Settings and prompt overlays on a controlled fixture (no live provider or save):

```sh
TIDEFALL_AGENTS_CAPTURE=1 ./desktop/headless.sh /tmp/tidefall-agents-proof
```

[Native captures and evidence](../../../docs/evidence/tidefall-agents/README.md).

## Starting valley

Head toward the water. Try diving under the pier, dropping wood and stone
over the spring, removing the four wheel mounts, or watering the soil beside
the pier. All blocks belong to the same streamed store. Checkpoints carry
the player, inventory, journal, weather timer, wave state and tracked IDs.

* Player motion runs at 120 fixed steps per simulation second. Water overlap
  uses submerged box volume with one-way buoyancy, drag and swimming input.
  The player does not displace parcels. Water is transparent to underwater
  material picks. Placement still requires empty space outside the player.
* The ordinary game updates all resident coarse water at 30 Hz through the
  native engine. Gravity and lateral transfers conserve whole water IDs
  and can follow excavated downhill channels beyond the authored pond.
  Missing regions and physical fragments are not empty destinations.
  The local wave solver still transports zero-sum offsets on the pond surface.
  This is a coarse approximation, not continuous 3D pressure or off-page flow.
* Loose non-grain blocks take one vertical grid step at 10 Hz. Stone and
  other heavy blocks exchange with liquid below. Wood and leaves can rise
  through liquid. This discrete rule does not resolve partial draft or
  continuous acceleration. The wagon is a supported assembly, not a vehicle
  drivetrain. Up to 128 loose parts can be tracked.
* Rain adds moisture to three garden sites. Growth needs moist soil, open
  space and a clear short sun ray. Biomass is external and moisture is a
  gate. Wind shifts a few supported tips. These local rules do not model
  global ecology or atmospheric transport.

## Physical material preview

Mining an ordinary supported material releases physical fragments instead of placing an instant copy in inventory; F is a separate collection action. Soil compaction, retained water, native thermal phases and attached vegetation have bounded material ledgers. Cutting an eligible small dry tree releases oriented wood and leaves, with actual contacts, elastic angular constraints and tensile bond failure. Unsupported combinations are refused rather than passed off as physical interactions. Read the [tested behavior and remaining limitations](../../../docs/TIDEFALL-LIVING-MATTER.md) before interpreting these as a general physics solver.

The headless runner uses the actual game, controller and native renderer, without AppKit/Metal or a Python substitute:

```sh
./desktop/headless.sh /tmp/tidefall-native-proof
```

The replay emits the real PPM frames, physical receipts and timing logs. The desktop presentation and Apple Silicon frame-rate target still need an actual Mac validation.

## Presentation audit

From examples/voxel-sandbox on an idle foreground desktop run

```sh
open -n -W --env TIDEFALL_BENCH=1 --stderr "$PWD/tidefall.csv" dist/Tidefall.app
```

The audit records 180 stationary frames with separate simulation, render,
transfer and presentation timing. Cached stationary frames cannot establish
moving-camera performance. The historical m2-180.csv covers an earlier scene
and is inapplicable to the streamed game. A fixed simulation rate is not FPS.

## Native spring title and review

The title uses a private seed 849 session. Its 67° camera descends toward the pier for the opening. The presentation clock targets 60 Hz. After frame 224 the view is held and only the reflected colour on identified spring water changes over a 24-second loop. There is no simulation step in the title. Open World and Load discard the preview. Pause uses the current expedition’s last visibility buffer. Bench mode skips title allocation.

The 5 s opening uses a lossless packed raster of [the approved SVG](../../../docs/brand/vloodx.svg) in `src/brand.blood`. The original Tidefall letter masks and crest path come from the Living Isles lettering study at `a1c6b8c4`. All drawing is native Blood. No film, Bloodshot executable or external asset cache is required.

Run the shared screen capture on Cloud from the repository root with Blood 0.0.30 on PATH.

```bash
out="$(mktemp -d)"
TIDEFALL_SHORE=1 BLOOD_JOBS=1 bash examples/voxel-sandbox/desktop/headless.sh "$out"
cat "$out/replay.log"
ls -lh "$out"/*.ppm
```

Return the log and 15 lossless 960×540 images. Review at original size and 320×180.

| Capture | Review |
| --- | --- |
| spawn, title-24, title-72 | Compare actual gameplay to the signature and the moving camera. |
| title-158, title-198, title-250 | Check the curl, letter counters and staggered entrance. |
| title-300, title-390, hover, focus | Check the resting view, water motion, midpoint and settled Controls focus. |
| pause, controls-0, controls-1 | Check the frozen world, confirmed save, gameplay and building bindings. |
| items-ready, items-equipped | Check 36 px icons, 84 px inspection view, glass hover, selected wood and consumed ingredients. |

The capture exercises the actual store/load helpers in a fresh directory under the temporary build workspace. It checks serialized expedition equality and zero preview ticks. Inventory uses a separate bag populated through the controller. Require zero unresolved rays in every logged view.

On an Apple Silicon test account run `bash examples/voxel-sandbox/desktop/build.sh` and open the resulting app. Verify skip, replay, all six actions, pause, save, reload, missing save, Controls, Inventory and Quit. Mouse hover, left/right arrows and controller bumpers move inventory focus. Click, Return or A selects. Escape or B cancels. C, Y or the recipe crafts with sufficient stock. Check 16:10 fullscreen, windowed and fractional scaling, letterbox misses, Command capture and returning to play. Measure presentation cadence and compare simulation timing against v0.8.3. Screenshots alone cannot validate input or FPS.


### Native menu review

The title and controls are drawn by Blood, including the private spring backdrop,
logo transition, focus states and material previews. Preview water ripples are
visual presentation in an isolated title scene, not a claim of a simulating
world while the game is paused. The save and expedition state are unchanged.

The native capture tool exercises 15 frames and the title, controls, inventory,
hover, pause and save/load routes. It does not qualify the physical Mac display
frame rate or every input device.

![Native Tidefall title](../../../docs/screenshots/tidefall/native-menu-084.png)

![Native Tidefall inventory](../../../docs/screenshots/tidefall/native-inventory-084.png)

### Companion controls and NVIDIA development model

In Settings → Agents, select **NVIDIA NEMOTRON 3.5** on the last catalog page,
then enable build plans and verify. This uses the existing NVIDIA credential
from the OpenCode CLI's local credential store with the pinned NVIDIA
development endpoint and model `nvidia/nvidia/nemotron-3.5-lightning-30b-a3b`.
The key is supplied only in the private child environment, not in the MCP
snapshot, files shared with the model, or user-visible logs. No account is
created and no paid fallback is used. The OpenCode 2.x standalone client is
preferred; the older 1.x CLI adapter retains its isolated flags. Hosted
OpenCode free-limit failures display an explicit quota message.

During play, press / and ask the companion for something. A model can inspect
its selected material, the **same inventory and quarry-tool unlock as the human player**, and near 5×5 samples plus the companion camera pose/orientation; it does
not receive arbitrary world coordinates, a save, a raw world handle, file or
shell access. It can propose at most 16 ordinary control actions at a time.
Review them and press Y to run them, or Escape to decline. Actions are consumed one movement/work step per normal 120 Hz game tick; Escape cancels an active sequence. Actions stop on a
blocked operation; the player sees the completion count. The companion has
its own pose, selected material and mining progress, but no independent bag or equipment. Mining, collection, crafting and placement update the same inventory shown in the human HUD. Crafting a quarry pick once equips both actors; selecting a material is not a grant of tools or stock.
It uses the same native walking/swimming collision and picking, mining,
collection, crafting and placement functions as the human. The companion pose and the one shared inventory
are persisted; in-flight control plans are not. Human and companion body overlap and placement are guarded. Falling matter and angular-body coupling still take only the human body in the engine API, so full companion coupling to moving physics remains unverified. The visible depth-tested name marker is not a 3D humanoid mesh.
Streaming remote regions, autonomous navigation across the whole world and
continuous multi-turn castle construction are not part of this milestone.

The original one-block player-assist path remains available for compatibility,
but a companion action never takes a coordinate, teleports or writes raw
terrain directly. A single approved sequence cannot silently become an
unbounded build.

Native castle QA (offline, no provider key or account required):

```sh
TIDEFALL_COMPANION_CASTLE=1 ./desktop/headless.sh /tmp/tidefall-castle-evidence
```

The fixture starts with a deliberately flat 32×32-cell site and 495 explicitly
seeded stock blocks in the single shared inventory. Construction itself uses only
ordinary controller movement/jumps, aimed native placements and inventory
transactions. It is separate from the saved player world and does not imply
the model built the entire castle. See [the evidence](../../../docs/evidence/tidefall-companion/README.md)
for the real NVIDIA first-stage receipt and complete deterministic castle proof.

### Shared-inventory save migration

Pre-shared Tidefall 0.8.6 saves stored one human bag and a separate companion
bag. The loader validates both original 14-slot bags, merges each material
exactly once, and preserves the permanent quarry-pick unlock if either
original bag had already earned it. A new marked save contains only the
shared bag; the companion record carries its pose and selected slot, not a
second bag. Loading the new format repeatedly never adds materials or
creates another pick.

Normal harvesting retains the 99-block-per-material limit. A legitimate old
save can temporarily contain up to 198 of a material because both old
inventories could contain 99. Those merged excess counts stay visible and
spendable in the shared HUD; harvesting into that material is refused until
its count falls below 99. Spending or crafting from any unrelated material
continues normally. Missing/invalid old bags, duplicate bags in new saves,
reserved-slot violations and counts beyond the provable two-bag maximum are
rejected without altering the saved file. Loading an old save only migrates in memory; the new marker is written when the player next saves. That new format is not intended to be loaded by the older two-bag executable.
