
# Phase 04 Variant Simplification — Final Design Revision

This revision supersedes the older 28-catalog design.

Runtime testing showed that four variants on every profession created too much catalog RNG for resource access.

The economy should encourage population expansion primarily through:

- higher stock throughput;
- more simultaneous restocks;
- more purchasing capacity;
- more Emerald-income capacity;

not through forcing the player to hunt too many catalog combinations.

## Final Variant Count

| Vanilla Profession | Variant Count | Final Variants |
|---|---:|---|
| Farmer | 3 | Crop Farmer, Provisioner, Livestock & Specialty Farmer |
| Fletcher | 3 | Forester, Archer Supplier, Hunter & Exotic Supplier |
| Mason | 3 | Quarry Supplier, Structural Builder, Decorative & Luxury Mason |
| Toolsmith | 3 | Mining & Industrial Supplier, Tool Specialist, Precious Materials Broker |
| Weaponsmith | 4 | Militia Supplier, Infantry Smith, Specialist Arms Smith, Elite Weaponsmith |
| Armorer | 4 | Militia Armorer, Iron Quartermaster, Heavy Armorer, Elite Armorer |
| Librarian | 2 | Scholar & Enchantment Librarian, Warchief & Utility Administrator |

Total:

```
3 + 3 + 3 + 3 + 4 + 4 + 2 = 22 catalog identities
```

No new custom Villager profession is introduced.

The variants remain trade-catalog identities inside vanilla professions.

## Why Resource Professions Use Only Three Variants

Farmer, Fletcher, Mason, and Toolsmith are core resource-access professions.

Too many variants in these professions can make essential resources feel locked behind RNG.

Three variants are enough to preserve specialization while keeping access reliable.

Population growth remains valuable because each additional Villager increases:

- available stock;
- restock throughput;
- trade volume;
- Emerald generation;
- military/economic capacity.

## Why Weaponsmith and Armorer Keep Four Variants

Weapons and armor are not basic resource bottlenecks.

Four variants still provide meaningful military progression:

- cheap mass supply;
- standard army supply;
- premium specialization;
- elite late-game supply.

This keeps military logistics interesting without making basic resource acquisition frustrating.

## Why Librarian Uses Two Variants

Four Librarian variants were too fragmented.

The final design uses only:

### Scholar & Enchantment Librarian

Focus:

- Paper
- Books
- Bookshelves
- Lapis-related knowledge economy
- enchantment support
- normal academic utility

### Warchief & Utility Administrator

Focus:

- Conscription Writ
- normal Banner convenience trade
- Compass
- Clock
- Spyglass
- administrative and exploration utility

This keeps the Warchief path easy to understand and prevents the player from needing to reroll many Librarians.

---

# Resource Ownership and Controlled Overlap

The economy allows limited overlap where it improves usability.

## Coal

Primary supplier:

```
Toolsmith
```

Secondary supplier:

```
Mason
```

Reason:

Coal fits mining/industry, but also fits Mason's quarry, smelting, brick, stone, and construction economy.

Mason may therefore provide limited Coal access.

Toolsmith must remain the better Coal supplier in:

- price;
- quantity;
- stock;
- progression.

## Iron

Primary supplier:

```
Toolsmith
```

Secondary convenience supplier:

```
Mason
```

Mason may sell limited Iron because Iron is heavily used in construction/infrastructure contexts.

Examples:

- rails;
- buckets;
- hoppers;
- structural utility;
- construction logistics.

However Mason must not become an alternative full metal merchant.

Recommended rule:

```
Toolsmith
→ cheap/moderate Iron
→ larger quantity
→ better stock

Mason
→ more expensive Iron
→ smaller quantity
→ lower stock
```

Iron overlap exists for convenience, not profession replacement.

## Gold

Primary:

```
Toolsmith only
```

Mason should not normally sell Gold.

## Redstone

Primary:

```
Toolsmith only
```

Redstone belongs to mining/industrial progression.

## Lapis Lazuli

Primary:

```
Toolsmith
```

Secondary controlled overlap may exist in Scholar/Enchantment Librarian if useful for enchantment support.

## Diamond

Primary:

```
Toolsmith
```

Diamond equipment may also appear through:

- Weaponsmith;
- Armorer;
- Tool Specialist.

Raw Diamond remains Toolsmith-owned.

## Netherite

Raw Netherite-related material:

```
Precious Materials Broker Toolsmith
```

Finished Netherite equipment:

- Elite Weaponsmith;
- Elite Armorer.

Mason does not sell Netherite.

---

# Resource Profession Final Responsibilities

## Farmer — 3 Variants

### Crop Farmer
- Wheat
- Carrot
- Potato
- Beetroot
- Seeds
- Pumpkin
- Melon

### Provisioner
- Bread
- Baked Potato
- cooked food
- Golden Carrot
- bulk food

### Livestock & Specialty Farmer
- Eggs
- Leather
- raw/cooked meat
- animal-feed crops
- specialty agriculture
- rare crop convenience

---

## Fletcher — 3 Variants

### Forester
- Logs
- Planks
- Sticks
- Saplings
- bulk common wood

### Archer Supplier
- Bow
- Arrows
- Flint
- Feathers
- String

### Hunter & Exotic Supplier
- String
- hunting-related resources
- uncommon Logs
- uncommon Saplings
- specialty forestry goods

Wood access remains primarily a Fletcher responsibility.

---

## Mason — 3 Variants

### Quarry Supplier
- Cobblestone
- Stone
- Deepslate
- Coal in limited overlap
- limited Iron convenience at later progression

### Structural Builder
- Stone Bricks
- Bricks
- polished/structural blocks
- Deepslate structural blocks
- limited Iron construction supply

### Decorative & Luxury Mason
- Granite
- Diorite
- Andesite
- Terracotta
- Glazed Terracotta
- Quartz
- premium decorative blocks

Mason's Coal/Iron overlap must remain weaker than Toolsmith.

---

## Toolsmith — 3 Variants

### Mining & Industrial Supplier
- Coal
- Copper
- Iron
- Redstone
- Lapis
- Gold
- industrial utility materials

This is the primary general resource supplier.

### Tool Specialist
- Pickaxe
- Axe
- Shovel
- Hoe
- Iron tools
- Diamond tools

### Precious Materials Broker
- premium Iron/Gold
- Lapis
- Diamond
- Netherite Scrap

This is the expensive late-game raw-resource path.

---

## Weaponsmith — 4 Variants

Unchanged:

- Militia Supplier
- Infantry Smith
- Specialist Arms Smith
- Elite Weaponsmith

---

## Armorer — 4 Variants

Unchanged:

- Militia Armorer
- Iron Quartermaster
- Heavy Armorer
- Elite Armorer

---

## Librarian — 2 Variants

### Scholar & Enchantment Librarian
- Paper
- Books
- Bookshelves
- enchantment-related economy
- Lapis support
- academic utility

### Warchief & Utility Administrator
- Conscription Writ
- Banner convenience
- Compass
- Clock
- Spyglass
- administration
- exploration utility

---

# Population Design After Simplification

The player should not need every catalog variant for the economy to function.

Population expansion now serves mainly to increase throughput.

Example:

```
1 Mining & Industrial Toolsmith
→ access to Iron/Coal/etc.

3 Mining & Industrial Toolsmiths
→ same resource identity
→ much larger available stock
→ much larger purchasing capacity
→ faster economic expansion
```

This is intentional.

The player expands the Village because additional workers increase economic capacity, not only because they unlock new catalog combinations.



---

# 0. Catalog Review — Profession and Variant Structure Only

This section intentionally hides:

- Novice / Apprentice / Journeyman / Expert / Master;
- Villager XP requirements;
- exact Emerald prices;
- trade stock;
- restock quantities;
- variant rarity weights.

Use this section only to review whether the **profession → variant → economic role** structure is correct before balancing.

## Farmer

### A — Crop Farmer
Focus:
- Wheat
- Carrot
- Potato
- Beetroot
- Pumpkin
- Melon
- common Seeds
- crop bundles
- basic planting supplies

Economic purpose:
- main crop-based Emerald income;
- cheapest agricultural producer;
- supports large crop farms.

### B — Provisioner
Focus:
- Bread
- Baked Potato
- cooked food
- Golden Carrot
- larger food bundles

Economic purpose:
- player food logistics;
- Villager population support;
- army provisioning.

### C — Livestock Supplier
Focus:
- Eggs
- Leather
- raw meat
- cooked meat
- animal-feed crops

Economic purpose:
- ranch / animal-farm economy;
- alternative food specialization.

### D — Specialty Grower
Focus:
- Pumpkin
- Melon
- Beetroot
- specialty Seeds
- Golden Carrot
- higher-value agricultural goods

Economic purpose:
- niche agriculture;
- later Village specialization rather than basic food production.

---

## Fletcher

### A — Forester
Focus:
- Sticks
- Oak Logs
- Planks
- Saplings
- bulk wood supply

Economic purpose:
- forestry-based Emerald income;
- cheap building wood.

### B — Archer Supplier
Focus:
- Flint
- Feathers
- Bow
- Arrows

Economic purpose:
- ranged military logistics;
- direct support for Archer Soldier and Bow Mercenary.

### C — Hunter Supplier
Focus:
- String
- Feathers
- Bow
- Arrows
- smaller specialized ranged supplies

Economic purpose:
- premium ranged / hunting convenience.

### D — Exotic Forester
Focus:
- Spruce Logs
- Jungle Logs
- uncommon Saplings
- uncommon wood supply

Economic purpose:
- builder convenience;
- uncommon forestry access.

---

## Mason

### A — Quarry Supplier
Focus:
- Cobblestone
- Stone
- Cobbled Deepslate
- Stone Bricks

Economic purpose:
- cheapest bulk construction supplier;
- quarry/building specialization.

### B — Structural Builder
Focus:
- Stone Bricks
- Deepslate
- Bricks
- Chiseled Stone Bricks
- prepared structural blocks

Economic purpose:
- ready-to-build structural materials;
- less raw processing for large construction.

### C — Decorative Mason
Focus:
- Granite
- Diorite
- Andesite
- polished stone
- Bricks
- Terracotta

Economic purpose:
- decorative construction;
- premium builder catalog.

### D — Luxury Mason
Focus:
- Terracotta
- Quartz Blocks
- Quartz Pillars
- Glazed Terracotta
- luxury decorative blocks

Economic purpose:
- expensive aesthetic construction;
- mature-city / palace-building supply.

---

## Toolsmith

### A — Mining Supplier
Focus:
- Coal
- Copper
- Iron
- Redstone
- Lapis Lazuli
- Gold

Economic purpose:
- cheapest raw mining-resource access;
- main supplier for players who do not want to mine everything personally.

### B — Industrial Supplier
Focus:
- Copper
- Iron
- Redstone
- Gold
- Lapis Lazuli
- industrial utility materials

Economic purpose:
- balanced infrastructure/resource supplier;
- Redstone and industrial development.

### C — Tool Specialist
Focus:
- Stone Pickaxe
- Stone Axe
- Stone Shovel
- Stone Hoe
- Iron Pickaxe
- Iron Axe
- Iron Shovel
- Iron Hoe
- full later higher-tier tool sets

Economic purpose:
- finished full-set tool supplier;
- convenience instead of raw materials.

### D — Precious Materials Broker
Focus:
- Iron
- Gold
- Lapis Lazuli
- Redstone
- later Diamond
- later Netherite-related material

Economic purpose:
- expensive early;
- valuable high-tier raw-resource specialist later.

---

## Weaponsmith

### A — Militia Supplier
Focus:
- Stone Sword
- Stone Axe
- Iron Sword
- Iron Axe
- Shield
- cheap mass military weapons

Economic purpose:
- inexpensive equipment for many basic troops.

### B — Infantry Smith
Focus:
- Stone Sword
- Stone Axe
- Iron Sword
- Iron Axe
- Shield
- organized infantry supply

Economic purpose:
- balanced regular-army weapon supplier.

### C — Specialist Arms Smith
Focus:
- higher-priced Iron weapons
- specialty offensive equipment
- later stronger weapons

Economic purpose:
- premium weapon specialization.

### D — Elite Weaponsmith
Focus:
- expensive early weapons
- high-tier offensive equipment
- later Diamond / Netherite weapon access

Economic purpose:
- deliberately weak value early;
- elite military supply late.

---

## Armorer

### A — Militia Armorer
Focus:
- Leather armor
- Chainmail
- basic Iron armor

Economic purpose:
- cheap early defense;
- affordable Mercenary/player equipment.

### B — Iron Quartermaster
Focus:
- Chainmail
- Iron Leggings
- Iron Chestplate
- organized Iron armor supply

Economic purpose:
- regular military armor logistics.

### C — Heavy Armorer
Focus:
- stronger Iron armor
- Iron Chestplate
- Iron Leggings
- later Diamond defensive equipment

Economic purpose:
- premium heavy-defense specialization.

### D — Elite Armorer
Focus:
- expensive Iron armor early
- later Diamond armor
- later Netherite armor

Economic purpose:
- elite defensive equipment;
- late-game military infrastructure.

---

## Librarian

### A — Scholar
Focus:
- Paper
- Books
- Bookshelves
- Glass
- Lanterns
- basic library utility

Economic purpose:
- cheapest academic / paper economy.

### B — Warchief Administrator
Focus:
- Paper
- Books
- Bookshelves
- administrative utility
- Conscription Writ in Phase 04B
- optional normal Banner convenience trade

Economic purpose:
- gateway to Warchief military administration.

Phase 04B implementation note:
- Conscription Writ and normal Banner convenience trades are guaranteed across all Librarian catalog variants at the intended tiers.
- Warchief Administrator remains the thematic strategic catalog, but basic Warchief access must not disappear because a Librarian rolled Scholar, Enchantment Specialist, or Utility.

### C — Enchantment Specialist
Focus:
- Books
- Bookshelves
- Lapis Lazuli
- enchantment-related goods
- later premium enchantment trades

Economic purpose:
- enchantment and knowledge specialization.

### D — Explorer / Utility Librarian
Focus:
- Compass
- Clock
- Spyglass
- Glass
- Lantern
- exploration utility

Economic purpose:
- exploration and convenience rather than core resource production.

---

## Review Summary

Current structure:

| Vanilla Profession | Variant A | Variant B | Variant C | Variant D |
|---|---|---|---|---|
| Farmer | Crop Farmer | Provisioner | Livestock Supplier | Specialty Grower |
| Fletcher | Forester | Archer Supplier | Hunter Supplier | Exotic Forester |
| Mason | Quarry Supplier | Structural Builder | Decorative Mason | Luxury Mason |
| Toolsmith | Mining Supplier | Industrial Supplier | Tool Specialist | Precious Materials Broker |
| Weaponsmith | Militia Supplier | Infantry Smith | Specialist Arms Smith | Elite Weaponsmith |
| Armorer | Militia Armorer | Iron Quartermaster | Heavy Armorer | Elite Armorer |
| Librarian | Scholar | Warchief Administrator | Enchantment Specialist | Explorer / Utility Librarian |

Questions to approve before further balancing:

1. Are these seven vanilla professions the correct economic scope?
2. Are all four variants for each profession meaningfully different?
3. Is any variant redundant?
4. Is any major resource category assigned to the wrong profession?
5. Is any profession still too "palugada"?
6. Is any profession too narrow to justify keeping multiple Villagers?
7. Does the structure sufficiently encourage Village population expansion?

---

# Phase 04A — Core Village Economy, Catalog Variants, and Early Pricing

## 1. Goal

Phase 04A builds the complete early-to-mid-game Village economy.

The player should be able to:

- specialize in one productive activity;
- sell its output for Emeralds;
- use Emeralds to obtain resources from other Villager professions;
- recognize useful Villager catalog variants before committing to the first trade;
- expand Village population because additional Villagers provide additional economic specialization.

Phase 04A covers:

- Novice;
- Apprentice;
- Journeyman;
- all seven core vanilla professions;
- four catalog variants per profession;
- entry-price differentiation between variants;
- guaranteed core trades;
- optional variant trades;
- stock/restock targets;
- pre-trade reroll and post-trade commitment rules.

Expert and Master late-game goods are finalized in Phase 04B.

---

# 2. Core Rule — 7 Vanilla Professions, 28 Catalog Identities

Phase 04A uses seven existing vanilla Villager professions:

1. Farmer
2. Fletcher
3. Mason
4. Toolsmith
5. Weaponsmith
6. Armorer
7. Librarian

No new custom profession identifier is required.

Each profession has four conceptual catalog variants:

    7 professions
    ×
    4 catalog variants
    =
    28 possible economic identities

A catalog variant is not a new profession.

Example:

    Toolsmith
    ├── Mining Supplier
    ├── Industrial Supplier
    ├── Tool Specialist
    └── Precious Materials Broker

All four are still vanilla Toolsmiths.

---

# 3. Villager Commitment Rule

The design intentionally preserves the familiar vanilla selection loop.

Before the Villager has ever traded:

    place workstation
    → Villager takes profession
    → inspect Novice trades
    → keep or reject
    → break workstation if rejected
    → reroll

After the first successful trade:

    catalog is considered committed
    → profession/trade identity should remain locked
    → breaking workstation must not be treated as a normal reroll method

Phase 04 must not fight this commitment model.

Instead, the design must make the catalog identity readable before the player trades.

---

# 4. Signature Novice Trade

Every catalog variant must expose at least one recognizable Novice trade.

The player should be able to open the trade UI and identify the variant immediately.

Example:

    Toolsmith A
    1 Emerald → 16 Coal
    = Mining Supplier

    Toolsmith C
    5 Emerald → Stone Pickaxe
    = Tool Specialist

The exact UI does not need a custom label if the trade itself clearly communicates the role.

The player should never need to level a Villager to Expert before learning what catalog it actually has.

---

# 5. Economic Caste System

Variants also have an economic caste.

The caste determines how attractive that Villager is in the early game.

| Caste | Meaning | Novice Pricing Philosophy |
|---|---|---|
| Economy | Bulk/basic supplier | cheap, high-stock, low-margin |
| Standard | balanced general supplier | moderate price and stock |
| Premium | specialized convenience | noticeably more expensive |
| Elite | future/high-value specialization | intentionally inefficient at Novice |

The purpose is not to make Elite automatically better.

The purpose is:

    early game
    → Economy / Standard Villagers are attractive

    developed Village
    → Premium / Elite Villagers become worth keeping

This encourages population expansion instead of immediately locking one "best profession" Villager.

---

# 6. Price Notation

Tables use these conventions:

    20 Wheat → 1E
    means player gives 20 Wheat and receives 1 Emerald.

    1E → 16 Cobblestone
    means player pays 1 Emerald and receives 16 Cobblestone.

    6E → Iron Pickaxe
    means player pays 6 Emeralds for one Iron Pickaxe.

Prices are **initial balance targets**, not immutable final numbers.

The first implementation should use these values closely enough to test the economy, then Phase 04B may adjust them after anti-arbitrage testing.

Stock notation:

- High: 12–16 uses before restock
- Medium: 6–10 uses
- Low: 2–5 uses
- Very Low: 1–2 uses

---

# 7. Farmer — Four Variants

## Farmer A — Crop Farmer

Caste: **Economy**

Identity:
- easiest agricultural Emerald income;
- cheap seeds/crops;
- high-volume crop loop.

### Novice

Player sells:

| Trade | Stock |
|---|---:|
| 20 Wheat → 1E | High |
| 22 Carrot → 1E | High |

Player buys:

| Trade | Stock |
|---|---:|
| 1E → 8 Wheat Seeds | High |
| 1E → 6 Carrot | High |

### Apprentice

| Trade | Stock |
|---|---:|
| 18 Potato → 1E | High |
| 1E → 8 Beetroot Seeds | Medium |
| 1E → 6 Potato | High |

### Journeyman

| Trade | Stock |
|---|---:|
| 8 Pumpkin → 1E | Medium |
| 8 Melon → 1E | Medium |
| 2E → 16 mixed crop bundle | Medium |

Role:
- strongest early Farmer for pure crop economy.

---

## Farmer B — Provisioner

Caste: **Standard**

Identity:
- prepared food;
- village population support;
- convenient logistics.

### Novice

| Trade | Stock |
|---|---:|
| 24 Wheat → 1E | High |
| 1E → 6 Bread | High |

### Apprentice

| Trade | Stock |
|---|---:|
| 1E → 5 Baked Potato | Medium |
| 2E → 8 Bread | Medium |
| 20 Beetroot → 1E | Medium |

### Journeyman

| Trade | Stock |
|---|---:|
| 3E → 8 cooked-food bundle | Medium |
| 3E → 4 Golden Carrot | Low |

Role:
- less efficient for raw Emerald farming than Crop Farmer;
- better for logistics and army food.

---

## Farmer C — Livestock Supplier

Caste: **Premium**

Identity:
- animal-oriented food and farm support;
- deliberately less attractive at Novice.

### Novice

| Trade | Stock |
|---|---:|
| 18 Egg → 1E | Medium |
| 3E → 4 raw meat bundle | Medium |

### Apprentice

| Trade | Stock |
|---|---:|
| 14 Leather → 1E | Medium |
| 3E → 4 Cooked Chicken | Medium |

### Journeyman

| Trade | Stock |
|---|---:|
| 4E → 6 cooked meat bundle | Medium |
| 2E → 8 animal feed crop bundle | Medium |

Role:
- useful for players with ranches;
- not intended to dominate early-game food economics.

---

## Farmer D — Specialty Grower

Caste: **Elite**

Identity:
- specialty crops;
- niche agricultural convenience;
- expensive early pricing.

### Novice

| Trade | Stock |
|---|---:|
| 10 Pumpkin → 1E | Medium |
| 3E → 4 Pumpkin Seeds | Low |

### Apprentice

| Trade | Stock |
|---|---:|
| 12 Melon → 1E | Medium |
| 3E → 4 Melon Seeds | Low |

### Journeyman

| Trade | Stock |
|---|---:|
| 16 Beetroot → 1E | Medium |
| 4E → 4 Golden Carrot | Low |

Role:
- intentionally not the first Farmer most players should choose;
- becomes valuable when the Village is large enough to support specialty agriculture.

---

# 8. Fletcher — Four Variants

## Fletcher A — Forester

Caste: **Economy**

### Novice

| Trade | Stock |
|---|---:|
| 32 Sticks → 1E | High |
| 1E → 8 Oak Logs | High |

### Apprentice

| Trade | Stock |
|---|---:|
| 12 Logs → 1E | High |
| 1E → 16 Planks | High |

### Journeyman

| Trade | Stock |
|---|---:|
| 2E → 4 common Saplings | Medium |
| 2E → 12 mixed Logs | Medium |

Role:
- forestry Emerald engine;
- cheap wood supplier.

---

## Fletcher B — Archer Supplier

Caste: **Standard**

### Novice

| Trade | Stock |
|---|---:|
| 26 Flint → 1E | Medium |
| 1E → 16 Arrows | High |

### Apprentice

| Trade | Stock |
|---|---:|
| 20 Feathers → 1E | Medium |
| 2E → 32 Arrows | Medium |

### Journeyman

| Trade | Stock |
|---|---:|
| 4E → Bow | Medium |
| 3E → 16 Flint/Feather ranged bundle | Medium |

Role:
- direct Phase 03.5 Archer/Mercenary ranged logistics.

---

## Fletcher C — Hunter Supplier

Caste: **Premium**

### Novice

| Trade | Stock |
|---|---:|
| 18 String → 1E | Medium |
| 3E → 8 Arrows | Medium |

### Apprentice

| Trade | Stock |
|---|---:|
| 12 Feathers → 1E | Medium |
| 4E → Bow | Low |

### Journeyman

| Trade | Stock |
|---|---:|
| 4E → 16 Arrow bundle | Medium |
| 5E → Bow + Arrow logistics value equivalent | Low |

Role:
- more expensive than Archer Supplier;
- specialized convenience rather than bulk economy.

---

## Fletcher D — Exotic Forester

Caste: **Elite**

### Novice

| Trade | Stock |
|---|---:|
| 40 Sticks → 1E | Medium |
| 3E → 4 uncommon Logs | Low |

### Apprentice

| Trade | Stock |
|---|---:|
| 3E → 4 uncommon Saplings | Low |
| 3E → 8 uncommon Planks | Medium |

### Journeyman

| Trade | Stock |
|---|---:|
| 5E → 8 mixed rare wood bundle | Low |
| 4E → 4 uncommon Saplings | Low |

Role:
- convenience for builders;
- intentionally weak as a pure Emerald generator.

---

# 9. Mason — Four Variants

Mason is one of the clearest examples of economic caste differentiation.

## Mason A — Quarry Supplier

Caste: **Economy**

### Novice

| Trade | Stock |
|---|---:|
| 24 Cobblestone → 1E | High |
| 1E → 16 Cobblestone | High |

### Apprentice

| Trade | Stock |
|---|---:|
| 20 Stone → 1E | High |
| 1E → 12 Stone | High |

### Journeyman

| Trade | Stock |
|---|---:|
| 2E → 16 Cobbled Deepslate | Medium |
| 2E → 12 Stone Bricks | Medium |

Role:
- cheap bulk construction;
- strong early Builder economy.

---

## Mason B — Structural Builder

Caste: **Standard**

### Novice

| Trade | Stock |
|---|---:|
| 28 Stone → 1E | High |
| 2E → 12 Stone Bricks | Medium |

### Apprentice

| Trade | Stock |
|---|---:|
| 3E → 16 Deepslate | Medium |
| 2E → 12 Bricks | Medium |

### Journeyman

| Trade | Stock |
|---|---:|
| 3E → 16 polished structural block | Medium |
| 3E → 16 building block bundle | Medium |

Role:
- less cheap than Quarry Supplier;
- better prepared construction materials.

---

## Mason C — Decorative Mason

Caste: **Premium**

### Novice

| Trade | Stock |
|---|---:|
| 32 Granite/Diorite/Andesite → 1E | Medium |
| 3E → 8 polished decorative stone | Medium |

### Apprentice

| Trade | Stock |
|---|---:|
| 3E → 8 Bricks | Medium |
| 4E → 8 Terracotta | Medium |

### Journeyman

| Trade | Stock |
|---|---:|
| 5E → 8 glazed/decorative block bundle | Low |
| 4E → 12 polished stone mix | Medium |

Role:
- expensive convenience;
- attractive after basic construction economy exists.

---

## Mason D — Luxury Mason

Caste: **Elite**

### Novice

| Trade | Stock |
|---|---:|
| 40 Stone-class blocks → 1E | Low |
| 5E → 8 premium decorative blocks | Low |

### Apprentice

| Trade | Stock |
|---|---:|
| 6E → 8 Quartz-related blocks | Low |
| 5E → 8 premium Terracotta/brick mix | Low |

### Journeyman

| Trade | Stock |
|---|---:|
| 8E → 12 Quartz building bundle | Low |
| 7E → 8 luxury decorative bundle | Low |

Role:
- deliberately poor early value;
- gives developed Villages access to expensive aesthetic resources.

This is the desired caste effect:

    early player
    → likely chooses Quarry Supplier

    wealthy builder / mature Village
    → keeps Luxury Mason too

---

# 10. Toolsmith — Four Variants

## Toolsmith A — Mining Supplier

Caste: **Economy**

This is intentionally the cheapest early Toolsmith.

### Novice

| Trade | Stock |
|---|---:|
| 18 Coal → 1E | High |
| 1E → 12 Coal | High |
| 2E → 8 Copper Ingots | Medium |

### Apprentice

| Trade | Stock |
|---|---:|
| 12 Copper Ingots → 1E | Medium |
| 3E → 4 Iron Ingots | Medium |

### Journeyman

| Trade | Stock |
|---|---:|
| 4E → 8 Redstone | Medium |
| 4E → 6 Lapis Lazuli | Medium |
| 5E → 4 Gold Ingots | Low |

Role:
- best early resource supplier;
- does not provide premium tools cheaply.

---

## Toolsmith B — Industrial Supplier

Caste: **Standard**

### Novice

| Trade | Stock |
|---|---:|
| 22 Coal → 1E | High |
| 2E → 8 Copper Ingots | Medium |

### Apprentice

| Trade | Stock |
|---|---:|
| 4E → 4 Iron Ingots | Medium |
| 4E → 8 Redstone | Medium |

### Journeyman

| Trade | Stock |
|---|---:|
| 5E → 4 Gold Ingots | Low |
| 5E → 8 Lapis Lazuli | Medium |
| 4E → utility mining bundle | Medium |

Role:
- balanced metal/utility access;
- slightly more expensive than Mining Supplier.

---

## Toolsmith C — Tool Specialist

Caste: **Premium**

The high Novice price is intentional.

The player should not automatically choose Tool Specialist as the only Toolsmith at the beginning.

### Novice

| Trade | Stock |
|---|---:|
| 24 Coal → 1E | Medium |
| 5E → Stone Pickaxe | Medium |
| 5E → Stone Axe | Medium |

### Apprentice

| Trade | Stock |
|---|---:|
| 8E → Iron Pickaxe | Low |
| 7E → Iron Axe | Low |
| 6E → Iron Shovel | Low |

### Journeyman

| Trade | Stock |
|---|---:|
| 10E → upgraded Iron tool | Low |
| 8E → utility tool bundle equivalent | Low |

Role:
- convenience and manufactured value;
- weaker than Mining Supplier for early raw-resource access.

---

## Toolsmith D — Precious Materials Broker

Caste: **Elite**

This Villager is intentionally unattractive to a poor early-game player.

Its purpose becomes clear only after Village expansion.

### Novice

| Trade | Stock |
|---|---:|
| 28 Coal → 1E | Low |
| 5E → 2 Iron Ingots | Low |

### Apprentice

| Trade | Stock |
|---|---:|
| 6E → 4 Gold Ingots | Low |
| 6E → 6 Lapis Lazuli | Low |

### Journeyman

| Trade | Stock |
|---|---:|
| 7E → 8 Redstone | Low |
| 7E → 6 Lapis Lazuli | Low |
| 8E → 4 Gold Ingots | Low |

Role:
- expensive setup;
- becomes the main high-tier material route in Phase 04B.

This creates the intended choice:

    early game
    Mining Supplier = cheap and useful

    later game
    Precious Materials Broker = worth adding as another Villager

The player is rewarded for expanding population instead of trying to force one Toolsmith to do everything.

---

# 11. Weaponsmith — Four Variants

## Weaponsmith A — Militia Supplier

Caste: **Economy**

### Novice

| Trade | Stock |
|---|---:|
| 24 Coal → 1E | Medium |
| 2E → Stone Sword | Medium |

### Apprentice

| Trade | Stock |
|---|---:|
| 5E → Iron Sword | Medium |

### Journeyman

| Trade | Stock |
|---|---:|
| 6E → Iron Sword | Medium |
| 4E → low-tier military supply | Medium |

Role:
- cheapest way to equip many basic units.

---

## Weaponsmith B — Infantry Smith

Caste: **Standard**

### Novice

| Trade | Stock |
|---|---:|
| 26 Coal → 1E | Medium |
| 3E → Stone Sword | Medium |

### Apprentice

| Trade | Stock |
|---|---:|
| 6E → Iron Sword | Medium |

### Journeyman

| Trade | Stock |
|---|---:|
| 7E → Iron Sword | Medium |
| 6E → military weapon logistics trade | Medium |

Role:
- balanced mass infantry supplier.

---

## Weaponsmith C — Specialist Arms Smith

Caste: **Premium**

### Novice

| Trade | Stock |
|---|---:|
| 30 Coal → 1E | Low |
| 5E → Stone Sword | Low |

### Apprentice

| Trade | Stock |
|---|---:|
| 8E → Iron Sword | Low |

### Journeyman

| Trade | Stock |
|---|---:|
| 10E → premium Iron weapon | Low |
| 8E → specialty military supply | Low |

Role:
- expensive early;
- reserved for stronger future catalogs.

---

## Weaponsmith D — Elite Weaponsmith

Caste: **Elite**

### Novice

| Trade | Stock |
|---|---:|
| 32 Coal → 1E | Low |
| 6E → Stone Sword | Low |

### Apprentice

| Trade | Stock |
|---|---:|
| 10E → Iron Sword | Low |

### Journeyman

| Trade | Stock |
|---|---:|
| 12E → Iron weapon | Very Low |
| 10E → elite weapon precursor trade | Very Low |

Role:
- intentionally overpriced in early tiers;
- becomes Diamond/Netherite weapon specialist in Phase 04B.

---

# 12. Armorer — Four Variants

## Armorer A — Militia Armorer

Caste: **Economy**

### Novice

| Trade | Stock |
|---|---:|
| 24 Coal → 1E | Medium |
| 3E → Leather Chestplate | Medium |

### Apprentice

| Trade | Stock |
|---|---:|
| 5E → Chainmail/basic armor piece | Medium |

### Journeyman

| Trade | Stock |
|---|---:|
| 7E → Iron armor piece | Medium |

Role:
- affordable defensive equipment for early Mercenaries/player.

---

## Armorer B — Iron Quartermaster

Caste: **Standard**

### Novice

| Trade | Stock |
|---|---:|
| 26 Coal → 1E | Medium |
| 4E → basic armor | Medium |

### Apprentice

| Trade | Stock |
|---|---:|
| 6E → Chainmail armor piece | Medium |

### Journeyman

| Trade | Stock |
|---|---:|
| 8E → Iron armor piece | Medium |
| 10E → Iron Chestplate | Low |

Role:
- main organized military armor supplier.

---

## Armorer C — Heavy Armorer

Caste: **Premium**

### Novice

| Trade | Stock |
|---|---:|
| 30 Coal → 1E | Low |
| 6E → basic armor piece | Low |

### Apprentice

| Trade | Stock |
|---|---:|
| 8E → Chainmail/Iron armor piece | Low |

### Journeyman

| Trade | Stock |
|---|---:|
| 12E → Iron Chestplate | Low |
| 10E → premium Iron armor piece | Low |

Role:
- poor early value;
- better high-tier defensive progression.

---

## Armorer D — Elite Armorer

Caste: **Elite**

### Novice

| Trade | Stock |
|---|---:|
| 32 Coal → 1E | Low |
| 7E → basic armor | Low |

### Apprentice

| Trade | Stock |
|---|---:|
| 10E → Iron armor piece | Low |

### Journeyman

| Trade | Stock |
|---|---:|
| 14E → Iron Chestplate | Very Low |
| 12E → elite armor precursor | Very Low |

Role:
- deliberately inefficient early;
- becomes Diamond/Netherite armor route in Phase 04B.

---

# 13. Librarian — Four Variants

## Librarian A — Scholar

Caste: **Economy**

### Novice

| Trade | Stock |
|---|---:|
| 24 Paper → 1E | High |
| 1E → Book | Medium |

### Apprentice

| Trade | Stock |
|---|---:|
| 3E → Bookshelf | Medium |

### Journeyman

| Trade | Stock |
|---|---:|
| 4E → library utility bundle | Medium |

Role:
- cheapest academic economy.

---

## Librarian B — Enchantment Specialist

Caste: **Premium**

### Novice

| Trade | Stock |
|---|---:|
| 28 Paper → 1E | Medium |
| 4E → Book | Low |

### Apprentice

| Trade | Stock |
|---|---:|
| 6E → Bookshelf / enchantment utility | Low |

### Journeyman

| Trade | Stock |
|---|---:|
| premium enchantment-related slot | Low |

Role:
- intentionally less efficient for Emerald farming;
- preserves recognizable Librarian specialization.

---

## Librarian C — Warchief Administrator

Caste: **Standard**

### Novice

| Trade | Stock |
|---|---:|
| 26 Paper → 1E | Medium |
| 2E → Book | Medium |

### Apprentice

| Trade | Stock |
|---|---:|
| 4E → Bookshelf | Medium |
| administrative utility precursor | Low |

### Journeyman

Phase 04B finalizes:

- Conscription Writ price;
- stock;
- optional Banner convenience trade.

Role:
- strategic military administration.

---

## Librarian D — Explorer / Utility Librarian

Caste: **Elite**

### Novice

| Trade | Stock |
|---|---:|
| 32 Paper → 1E | Low |
| 5E → utility item | Low |

### Apprentice

| Trade | Stock |
|---|---:|
| 6E → exploration/library utility | Low |

### Journeyman

| Trade | Stock |
|---|---:|
| 8E → advanced utility item | Low |

Role:
- expensive convenience;
- not intended as the primary Emerald-income Librarian.

---

# 14. Why Different Novice Prices Matter

The design intentionally avoids this problem:

    Player finds first Toolsmith
    → Toolsmith immediately sells best-value tools/resources
    → player never needs another Toolsmith

Instead:

    Mining Supplier
    → cheap raw materials
    → attractive early

    Tool Specialist
    → manufactured convenience
    → expensive early

    Precious Materials Broker
    → poor early value
    → valuable later

This makes Village expansion economically meaningful.

The same principle applies to Mason, Weaponsmith, Armorer, Librarian, Farmer, and Fletcher.

---

# 15. Core Trade Safety

Variants may differ strongly, but the economy must not deadlock.

Rules:

1. Every profession must have useful Novice trades.
2. Economy/Standard variants should cover basic needs cheaply.
3. Premium/Elite variants may be inefficient early but become valuable later.
4. Critical resource categories must exist across progression without requiring an ultra-rare perfect roll.
5. Iron must have at least one reliable Toolsmith route.
6. food must have at least one reliable Farmer route.
7. basic wood must have at least one reliable Fletcher route.
8. basic stone must have at least one reliable Mason route.
9. Warchief Administrator Librarian must clearly reveal itself before the first trade.
10. Conscription Writ itself is finalized in Phase 04B.

---

# 16. Variant Distribution Target

Initial target:

| Caste | Approximate Weight |
|---|---:|
| Economy | 35% |
| Standard | 30% |
| Premium | 20% |
| Elite | 15% |

This does not need to be exactly identical for every profession.

The key principle:

- useful basic catalogs should be common;
- premium catalogs should be less common;
- elite catalogs should feel valuable;
- no catalog should require absurd reroll grinding.

Do not use extreme rarity such as 1–2% for required economic roles.

---

# 17. Phase 04A Checkpoint

Phase 04A is complete when:

- all 7 vanilla professions have 4 recognizable catalog variants;
- all 28 catalog identities are readable from Novice trades;
- pre-trade reroll remains possible;
- first trade acts as commitment;
- Economy/Standard variants provide viable early-game choices;
- Premium/Elite variants are intentionally more expensive at Novice;
- farming, forestry, quarrying, mining, and paper/library playstyles can generate Emeralds;
- player can buy basic food, wood, stone, Coal, Copper, Iron, Gold, Redstone, Lapis, tools, weapons, Bow/Arrows, and armor;
- stock and restock do not make one Villager equivalent to an infinite shop;
- basic economy does not require owning every catalog variant.

Phase 04B then completes high-tier progression and final balancing.

---

## 18. Current Implementation Status

Phase 04A is now implemented in the repository.

### Runtime Architecture

The implementation uses the current vanilla `minecraft:villager_v2` definition as the base and adds 28 Warchief catalog component groups.

Each of the seven supported vanilla professions has four trade-table variants:

- Economy weight: 35
- Standard weight: 30
- Premium weight: 20
- Elite weight: 15

When a Villager receives one of the supported professions through its normal `minecraft:become_<profession>` event, the event immediately selects one catalog variant and applies its `minecraft:economy_trade_table`.

The original vanilla trade table remains present in the base profession component as a safety fallback for transformation/cure or other edge paths that do not run the patched profession-selection event.

### Implemented Files

Phase 04A adds 28 files under:

```
behavior_pack/trading/economy_trades/
```

and adds:

```
behavior_pack/entities/villager_v2.json
```

as the vanilla-derived Villager V2 override containing catalog selection.

### Scope Implemented

Custom Phase 04A pricing is implemented for:

- Novice;
- Apprentice;
- Journeyman.

Expert and Master temporarily inherit their corresponding vanilla profession tiers.

They are intentionally not finalized in Phase 04A.

Phase 04B will replace/finalize those tiers with:

- Diamond economy;
- Netherite-related economy;
- Conscription Writ;
- final high-tier caste identity;
- final anti-arbitrage balancing.

### Concrete Mapping of Conceptual Bundles

Some design-table entries were conceptual descriptions rather than valid Minecraft item identifiers.

The implementation translates them to concrete vanilla items.

Examples:

- Crop Farmer "mixed crop bundle" → Wheat.
- Provisioner "cooked-food bundle" → Cooked Chicken.
- Livestock Supplier "cooked meat bundle" → Cooked Beef.
- Mason structural/decorative bundles → concrete Stone Brick / polished / Terracotta entries.
- Toolsmith utility bundles → concrete Redstone, Lapis, Gold, or Iron-tool entries.
- Weapon/armor precursor concepts → concrete current-tier weapons, shields, and armor pieces.

These mappings preserve the intended catalog identity without adding custom bundle items in Phase 04A.

### Anti-Arbitrage Price Change

One planned price was changed during implementation:

```
Forester:
1E → 8 Oak Logs
```

was changed to:

```
Forester:
3E → 8 Oak Logs
```

Reason:

```
8 Logs
→ 32 Planks
→ 64 Sticks
→ two 32-Stick sell trades
→ 2 Emeralds
```

At a 1-Emerald purchase price this creates direct renewable merchant arbitrage.

The implemented 3-Emerald price preserves the Forester convenience role while making that conversion loss-making.

### Current Compatibility Scope

The catalog-variant selector is implemented for `minecraft:villager_v2`, which is the modern economy Villager path used by current Bedrock profession tables.

The legacy `minecraft:villager` path is not given the 28-variant selector in Phase 04A and retains its vanilla legacy trade behavior.

### Required Runtime Verification

- [ ] Normal adult Villager can become each of the seven targeted professions.
- [ ] Novice trade screen clearly reveals the selected variant.
- [ ] Breaking the workstation before the first trade allows profession/catalog reroll.
- [ ] First successful trade preserves the Villager profession/catalog under normal vanilla locking behavior.
- [ ] Variant remains stable through save/reload.
- [ ] Economy/Standard/Premium/Elite prices visibly differ.
- [ ] Villager can level from Novice to Apprentice and Journeyman.
- [ ] Farmer specialization can generate Emeralds.
- [ ] Fletcher forestry specialization can generate Emeralds.
- [ ] Mason/quarry specialization can generate Emeralds.
- [ ] Toolsmith mining specialization can generate/use resource economy.
- [ ] Weaponsmith and Armorer catalogs provide military equipment.
- [ ] Archer Supplier sells Bow/Arrow logistics compatible with Phase 03.5.
- [ ] No obvious direct buy/sell Emerald loop exists in basic testing.
- [ ] Cured/transformed Villager fallback behavior is observed and documented before Phase 04B.

### Package Output Name

Phase 04A package output:

```
Warchief_Village_0-4-0.mcaddon
```

Versioning convention:

```
Phase 04A → 0.4.0
Phase 04B → 0.4.1
Phase 05  → 0.5.0
```

---

## 19. Runtime Fix — Single Active Trade Table and Novice Full Catalog

The first Phase 04A runtime implementation activated the vanilla profession trade table first and then attempted to replace it with a Warchief catalog trade table.

That architecture did not reliably expose the custom catalog in-game.

The implementation has been corrected.

### Active Trade Table Rule

For the seven targeted professions, the base vanilla profession component group now keeps its normal profession behavior, workstation role, family, and visual variant, but no longer directly provides `minecraft:economy_trade_table`.

Exactly one Warchief catalog component group provides the active trade table.

Before a profession/catalog is assigned, all 28 Warchief catalog groups are removed. One catalog is then selected using the existing Economy / Standard / Premium / Elite weights.

This prevents a vanilla trade table from being initialized first and persisted before the selected Warchief table becomes active.

### Vanilla Trades Are Preserved

Each Warchief variant trade table is built from the current vanilla profession trade table.

No vanilla tier is removed.

Instead, the Warchief additions are appended to the vanilla Novice tier.

Therefore:

```
Vanilla trades
+
Warchief variant trades
```

are both visible in the same Villager.

### All Warchief Additions Are Visible at Novice

Custom Warchief economy trades no longer require Apprentice, Journeyman, Expert, or Master unlocks.

All custom catalog-defining trades are exposed immediately in the Novice screen.

Examples include:

- Toolsmith Mining Supplier resource trades;
- Toolsmith Precious Materials Diamond and Netherite Scrap;
- Weaponsmith Diamond/Netherite weapon access for the appropriate variant;
- Armorer Diamond/Netherite armor access for the appropriate variant;
- Librarian Warchief Administrator Conscription Writ;
- Mason construction specialization;
- Fletcher forestry/ranged specialization;
- Farmer food/agriculture specialization.

Vanilla profession leveling remains intact and can still reveal the normal vanilla higher-tier trades.

The level system is therefore no longer used to hide the custom Warchief catalog identity.

### Design Reason

The player must be able to inspect a fresh Villager and understand its economic role before making the first trade.

The intended loop is:

```
assign workstation
→ open Novice trade screen
→ inspect full Warchief catalog identity
→ keep or reroll
→ first trade commits the Villager
```

---

## 20. Tier Redistribution and Emerald-Income Rule

The previous temporary implementation exposed every Warchief-added trade at Novice to verify that catalog selection was working.

After runtime confirmation, the catalog is now redistributed across normal Villager progression.

The final Phase 04A rule is:

```
Novice      → signature catalog + basic income
Apprentice  → secondary income + better basic supply
Journeyman  → main specialization
Expert      → premium / Diamond access
Master      → rare / Netherite-related access where appropriate
```

The full Warchief catalog is no longer dumped into Novice.

A fresh Villager still reveals its variant through its signature Novice trades.

### Mandatory Emerald-Income Rule

Every one of the 28 catalog variants now has at least one custom trade at **every Villager tier** where:

```
player item(s) → Emerald
```

This is deliberate.

The economy should make Emerald acquisition easier for players who specialize in production.

Examples:

- Farmer: crops, animal products, specialty produce.
- Fletcher: sticks, logs, flint, feathers, string, hunting/forestry materials.
- Mason: stone, deepslate, clay, decorative materials.
- Toolsmith: coal, copper, iron, redstone, gold, and high-tier materials.
- Weaponsmith: coal, iron, flint, gold, Diamond at high tier.
- Armorer: coal, iron, leather, gold, Diamond at high tier.
- Librarian: paper, books, writable books.

Vanilla buy-from-player trades are also preserved, so a Villager may expose more than one Emerald-income trade at a given level.

### Spawned Villager Support

The vanilla `minecraft:villager_v2` spawn flow can add a profession component group directly from `minecraft:entity_spawned` / `minecraft:spawn_*` without calling `minecraft:become_<profession>`.

The Phase 04A selector now patches those direct spawn branches too.

Therefore both of these paths select a Warchief catalog:

```
workstation profession assignment
→ minecraft:become_<profession>
→ catalog variant

direct spawned/professioned Villager
→ minecraft:entity_spawned / minecraft:spawn_*
→ catalog variant
```

The catalog weights remain:

- Economy: 35
- Standard: 30
- Premium: 20
- Elite: 15

### High-Tier Placement

Examples of Warchief-added high-tier placement:

- Diamond resource access: Expert/Master Toolsmith.
- Diamond tools: Expert/Master Tool Specialist.
- Netherite Scrap: Master Precious Materials Broker.
- Diamond Sword: Expert/Master Weaponsmith variants.
- Netherite Sword: Master Elite Weaponsmith.
- Diamond armor: Expert/Master Armorer variants.
- Netherite armor: Master Elite Armorer.
- Conscription Writ: Journeyman Warchief Administrator Librarian.

This restores meaningful Villager leveling while preserving early catalog readability.


### Phase 04B Handoff Complete

Phase 04B has finalized Expert/Master pricing, Diamond/Netherite access, and Warchief strategic trades.

Phase 04A remains the source of truth for:

- the 28 catalog identities;
- Novice–Journeyman structure;
- spawned-Villager catalog routing;
- one Emerald-income path per tier.

See:

```
docs/phase/PHASE_04B_WARCHIEF_HIGH_TIER_BALANCE.md
```

for final Expert/Master balance.


---

## 21. Resource Variant Simplification After Play-Test

Runtime testing showed that four variants were too fragmented for the main resource bottlenecks.

The design is revised so population expansion increases **trade quantity and throughput** more than it increases catalog lottery complexity.

### Toolsmith — 3 Variants

```
Mining & Industrial Supplier   50%
Tool Specialist               30%
Precious Materials Broker     20%
```

Mining Supplier and Industrial Supplier are merged.

The merged resource supplier covers:

- Coal;
- Copper;
- Iron;
- Redstone;
- Lapis Lazuli;
- Gold;
- bulk mining resources.

Tool Specialist remains the manufactured-tool route.

Precious Materials Broker remains the late-game Diamond / Netherite-related route.

### Mason — 3 Variants

```
Quarry Supplier               45%
Structural Builder            35%
Decorative & Luxury Mason     20%
```

Decorative Mason and Luxury Mason are merged.

The merged catalog covers both normal decorative and premium building resources:

- Granite;
- Diorite;
- Andesite;
- polished stone;
- Terracotta;
- glazed Terracotta;
- Quartz;
- other premium decorative blocks.

### Faster Resource Leveling

Custom resource trades now grant more trader XP.

| Tier | Main Resource Supplier XP |
|---|---:|
| Novice | 6 |
| Apprentice | 12 |
| Journeyman | 20 |
| Expert | 28 |
| Master | 36 |

Tool Specialist and Precious Materials Broker also receive increased custom trade XP, but slightly lower than the bulk resource suppliers.

The goal is:

> If the player actively buys or sells resources, that Villager should level noticeably faster.

The player should not need excessive repetitive trades merely to unlock the next resource tier.
