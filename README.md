<div align="center">

![PaleoGonkz](https://cdn.modrinth.com/data/cached_images/0b6c7aae1d830053f89e8b4f556541a1663c6c90_0.webp)

# 🦴 PaleoGonkz

### *Explore wild lands, unearth the past, and build a homestead among the dinosaurs.*

[![Modrinth](https://img.shields.io/badge/Modrinth-PaleoGonkz-1bd96a?logo=modrinth&logoColor=white)](https://modrinth.com/modpack/paleogonkz)
[![Downloads](https://img.shields.io/modrinth/dt/paleogonkz?logo=modrinth&label=downloads&color=1bd96a)](https://modrinth.com/modpack/paleogonkz)
![Minecraft](https://img.shields.io/badge/Minecraft-1.20.1-8b5a2b)
![Forge](https://img.shields.io/badge/Loader-Forge-dc6b2f)
![Status](https://img.shields.io/badge/Status-Alpha-e8b13a)

</div>

---

> **📍 Dig Site Log, Entry #6**
>
> The bones are in the ground. The DNA is in the lab. The eggs are warm.
> The fences are... probably fine.

**PaleoGonkz** is a semi-cozy prehistoric survival modpack built around **Fossils and Archeology**. Dig up fossils, extract their DNA and hatch creatures that have been extinct for millions of years. Then build them a home: paddocks, labs, museums, and the farms to feed them all.

This repository is the pack's **field journal**. It holds the configs, the custom fixes, the tools used to build the pack, and the full record of what's inside. To **play** the pack, grab it from **[Modrinth](https://modrinth.com/modpack/paleogonkz)**.

---

## 🧭 Expedition Contents

| Path | What you'll find |
|---|---|
| [`config/`](config) | Every mod config, tuned for the pack |
| [`defaultconfigs/`](defaultconfigs) | World and server defaults applied to new worlds |
| [`fixes/datapack/`](fixes/datapack) | **PaleoGonkz Fixes** datapack: recipes, loot tables and duplicate-creature cleanup |
| [`fixes/resourcepack/`](fixes/resourcepack) | **PaleoGonkz Fixes** resource pack: model and animation fixes |
| [`tools/`](tools) | Scripts that build the fixes and the server files, plus the Fossils and Archeology server fix |
| [`MODLIST.md`](MODLIST.md) | All 208 mods, with versions and links |
| [`CHANGELOG.md`](CHANGELOG.md) | What changed, and why |
| 🌿 [`paleogonkz-5`](https://github.com/RadicalClippy/PaleoGonkz/tree/paleogonkz-5) | The PaleoGonkz 5 (Fabric) branch, preserved for legacy worlds |

> 🚫 **No mod jars live here.** Every mod belongs to its author and is downloaded from Modrinth or CurseForge.

---

## 🦕 What's in the Pack

| | |
|---|---|
| 🦴 **The Core** | Fossils and Archeology Revival, Refreshed and Expanded Fossils: one progression, **fossil → DNA → egg → creature**, and more than 100 prehistoric animals |
| 🌍 **Explore** | Tectonic, Oh The Biomes We've Gone, Nature's Spirit, Streams Reflowing, The Aether, The Bumblezone and a pile of ruins |
| ⚙️ **Engineer** | Create, Steam 'n' Rails, Mekanism, Refined Storage |
| 🌾 **Settle Down** | Farmer's Delight and friends, Spice of Life: Onion, the full Macaw's collection, Minecraft Comes Alive |
| ✈️ **Travel** | Immersive Aircraft, Civilian Aviation, Waystones, Distant Horizons |
| 🎙️ **Play Together** | Simple Voice Chat, FTB Essentials, Gravestones, WaterFrames |
| 🎪 **Kitchen Sink** | Mythic Mounts, Rats and a Blåhaj, because why not |

The full list is in **[MODLIST.md](MODLIST.md)**.

---

## ⬇️ Installing

1. Install **PaleoGonkz** from [Modrinth](https://modrinth.com/modpack/paleogonkz) using the Modrinth App or any launcher that supports `.mrpack`.
2. Launch it once. **Mod Checker Reworked** will list the handful of mods that are only on CurseForge and link you to each one.
3. Download them, restart, and go dig something up.

**Coming from PaleoGonkz 5?** PG6 moved from Fabric to Forge, so you'll need a **new world**. Keep PG5 as a separate profile if you're still playing an old one. Its configs and mod list are preserved on the **[`paleogonkz-5`](https://github.com/RadicalClippy/PaleoGonkz/tree/paleogonkz-5)** branch.

---

## 🧬 Lab Notes

### PaleoGonkz Fixes
A small datapack and resource pack that smooth out the rough edges between mods:

- 🔪 Restores **302 cutting-board recipes** that Farmer's Delight 1.3.4 was rejecting
- 🍲 Brings back mushroom stew, beetroot soup and rabbit stew
- 🐟 Removes **duplicate creatures** so each species exists only once
- 🦖 Keeps a single **Kronosaurus**, and fixes the **Postosuchus** run animation
- 🎁 Repairs broken loot tables (tortoise scutes, avocado leaves, Aether Villages supplies)

The datapack loads globally through Moonlight, so it applies to every world. **Keep the resource pack enabled.**

### Fossils and Archeology Server Fix
A tiny coremod that lets **Fossils and Archeology Refreshed** boot on a dedicated server. It patches the mod while it loads and never changes the original jar. The source is in [`tools/tanystropheus_serverfix/`](tools/tanystropheus_serverfix).

### Rebuilding the fixes
```bash
python -I tools/build_pack.py <profile_dir> <vanilla_1.20.1.jar>
```
Each script in [`tools/`](tools) explains its usage on its first line.

---

## 🐛 Found Something That Bites?

PaleoGonkz is in **alpha**, so expect a few escaped specimens. **[Open an issue](../../issues/new/choose)** and pick a form:

| Form | Use it when |
|---|---|
| 🐛 **Bug Report** | Something isn't working the way it should |
| 💥 **Crash Report** | The game crashed, froze or won't start |
| 🥚 **Suggestion** | You have an idea, or a mod you'd like added |

Upload logs and crash reports to **[mclo.gs](https://mclo.gs)** and paste the link, so your issue stays readable.

---

## 🦕 More From Radical Clippy

**Resource packs made for PaleoGonkz** (also available on their own):

- 🐟 **[F&A Aquatic Variants](https://modrinth.com/resourcepack/fa-aquatic-variants):** skin variants for some of Fossils and Archeology's aquatic creatures
- 🖼️ **[PaleoGonkz Loading Background](https://modrinth.com/resourcepack/pg-loading-background):** a Fossils and Archeology–themed loading screen

**Other modpacks:**

| Modpack | What it's about | Version |
|---|---|---|
| 🔴 **[PokeGonk](https://modrinth.com/modpack/pokegonkreborn)** | A Cobblemon-inspired pack: catch, battle, explore caves and build your dream home | 1.21.1 |
| ☣️ **[GonkFi: Pandemic](https://modrinth.com/modpack/gonkfi-pandemic)** | Survive a world full of parasites and aliens, armed with nuclear tech | 1.12.2 |
| 🌪️ **[Gonk Chaos](https://modrinth.com/modpack/gonkchaos)** | A world on the edge of oblivion, with Ice and Fire creatures and the Wither Storm | 1.20.1 |
| 🍵 **[Gonk Matcha Flavoured](https://modrinth.com/modpack/gonk-matcha-flavoured)** | A lightweight vanilla+ Fabric pack made for Matcha Flavoured | 26.2 |

---

## 🪶 Credits

**PaleoGonkz** is created, curated and maintained by **Radical Clippy / Agent118_USS**.

Huge thanks to every mod author whose work makes this pack possible, especially the **Fossils and Archeology** teams. Each mod is the property of its author and is covered by its own license.

AI was used to assist with the pack's description, changelogs, and the PaleoGonkz Fixes datapack. Every change was reviewed and tested by hand.

The configs, fixes and tools here are **All Rights Reserved** unless a file says otherwise. The server fix is MIT-licensed.

<div align="center">

---

*🦖 Clever girl.*

</div>
