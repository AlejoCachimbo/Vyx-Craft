# Vyx Client Bridge (`vyx_client_bridge`)

Lightweight NeoForge 1.21.1 companion micro-mod for Vyx-Craft combining two client/server bridges in one ~350-LOC JAR:

1. **Native Jade Plugin (`@WailaPlugin("vyx")`)**:
   - `VyxJadeDataProvider`: O(1) server-to-client entity telemetry reading Vyx `persistentData` keys (`vyx_tier`, `vyx_hit_cap`, `vyx_party_mult`, `vyx_asc_id`, `vyx_bar_phase`, `vyx_asc_shielded`, `vyx_res_school`, `vyx_res_exp`, `vyx_res_cd`, `vyx_res_shred_exp`) with world-restart clock guards and fast-path exit on normal mobs.
   - `VyxJadeClientProviders`: Renders Boss Tier, Single-Hit Cap, Party Scaling, Ascendant Phase & Shield warning (`vyx:boss_info`), and live colored Elemental Resonance Mark progress bar + Thermal Shock Armor Shred (`vyx:resonance`) natively inside Jade's HUD frame.
2. **Atmosphere State Bridge (`vyx:atmosphere_state`)**:
   - `VyxAtmospherePayload` + `VyxAtmosphereBridge`: Optional `playToClient` NeoForge custom payload sent by `kubejs/server_scripts/vyx_waypoint_sync.js` during Blood Moon, Starfall, Solar Flare, Void Rift, Twilight Eclipse, and other World Surges.
   - `VyxAtmosphereClient`: Smoothly lerped `ViewportEvent.ComputeFogColor` and `ViewportEvent.RenderFog` sky/horizon fog tinting (Iris-aware so shaderpacks are complemented rather than fought).

## Build

```bash
bash scripts/vyx-client-bridge/build.sh
```

Outputs `scripts/vyx-client-bridge/dist/vyx-client-bridge-1.0.0-1.21.1.jar`.
Uses `JAVA_HOME` (or `/home/alejo/.cache/vyx-testserver/jdk`), `MC_LIBRARIES` (or `/home/alejo/.cache/vyx-testserver/client/mc/libraries`), and `JADE_JAR` (or `/home/alejo/.cache/vyx-testserver/inst-a/mods/Jade-1.21.1-NeoForge-15.11.0.jar`).
