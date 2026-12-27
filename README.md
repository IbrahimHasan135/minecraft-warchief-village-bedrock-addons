# Minecraft Warchief Village Bedrock Add-On

## Target Platform

- Minecraft Bedrock: `1.26.40`
- Manifest format: `2`
- Script API: `@minecraft/server` `2.9.0` stable
- Namespace: `warchief`
- Beta APIs: not enabled

## Build

Install dependencies and compile TypeScript into the Behavior Pack script folder:

```bash
npm install
npm run build
```

Run local static validation:

```bash
npm run validate
```

## Local builds for QC

Run from the repository root with Node.js 24 and Python 3.10+. The tests compile TypeScript, exercise the scripts in a simulated world and inspect the generated packs in memory.

```bash
npm test
npm run validate
npm run package
npm run package:phase6
```

- [Phase 05 population and attacks](docs/phase/PHASE_05_POPULATION_AND_RANDOM_ATTACKS.md) uses `dist/Warchief_Village_0-5-0.mcaddon`. Activate both packs in a copy of the world. Attacks can kill villagers.
- [Phase 06 worldgen research and QC](docs/WORLDGEN_RESEARCH.md) covers nine permanent layouts, the optional patrol rule and the A/B/C world comparison. Test on new terrain. Keep the old Scout Camp preview disabled.
- For a clean import use `dist/Warchief_Village_Phase_06_0-6-1.mcaddon`. It includes the Phase 05 BP and RP and both optional packs. If Phase 05 is already installed, import only `dist/Warchief_Village_Worldgen_0-6-1.mcpack` and `dist/Warchief_Village_Patrols_0-6-1.mcpack`.
- Open `dist/Warchief_Village_Phase_06_0-6-1.html` locally to inspect the generated layouts and copy placement commands. The schematic preview does not simulate Bedrock terrain or mobs.

## Phase Docs

- Phase 00: `docs/phase/Phase_00_Foundation_and_Versioning.md`
- Phase 01: `docs/phase/Phase_01_Vanilla_Prototype_Units.md`

TypeScript source lives in `src/`. The core compiles to `behavior_pack/scripts/` and the optional Worldgen module compiles separately to `build/phase06/`. Use `npm run package:phase6` to rebuild the imports and atlas.
