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
```

Import only `dist/Warchief_Village_Phase_06_0-6-2.mcaddon`. Activate Warchief Village BP and RP 0.6.2. Disable the old standalone Worldgen, Patrols and Scout Camp packs. The two phases share a single behavior pack and do not require Beta APIs. Test with cheats on a new normal Overworld or in a backed-up copy. Attacks can kill villagers.

- [Phase 05 QC](docs/phase/PHASE_05_POPULATION_AND_RANDOM_ATTACKS.md) covers the 64-block bell search, defender replenishment and randomized waves.
- [Phase 06 QC](docs/WORLDGEN_RESEARCH.md) covers natural generation, the nine structure IDs, twelve layouts and native patrols. Check natural terrain before using `/place` on an empty test site.

## Phase Docs

- Phase 00: `docs/phase/Phase_00_Foundation_and_Versioning.md`
- Phase 01: `docs/phase/Phase_01_Vanilla_Prototype_Units.md`

TypeScript in `src/` compiles to `behavior_pack/scripts/`. The packaging step also generates Jigsaw JSON and structure files directly in the BP archive. The older `npm run package:phase6` command is an alias for the same build.
