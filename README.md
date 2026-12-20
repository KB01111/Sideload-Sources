<div align="center">

<img src="assets/og-image.png" alt="Kevin's GitHub Sideload Source" width="100%">

# Kevin's GitHub Sideload Source

**55 sideloadable iOS apps. Every IPA comes directly from its upstream GitHub Release.**

No repacks. No mystery mirrors. No account required to browse.

**Jump to:** [Install](#add-the-source) · [Browse all 55 apps](https://kb01111.github.io/Sideload-Sources/apps/) · [Catalog](#catalog) · [Auto-updates](#how-automatic-updates-work) · [Safety](#safety-and-expectations) · [Contribute](#contributing)

[![Apps](https://img.shields.io/badge/apps-55-0A84FF?style=for-the-badge)](source.json)
[![Auto-updated](https://img.shields.io/badge/catalog-auto--updated-30D158?style=for-the-badge)](.github/workflows/update-tweaked-apps.yml)
[![Updater](https://img.shields.io/github/actions/workflow/status/KB01111/Sideload-Sources/update-tweaked-apps.yml?branch=main&label=updater&style=for-the-badge)](https://github.com/KB01111/Sideload-Sources/actions/workflows/update-tweaked-apps.yml)
[![Validated](https://img.shields.io/github/actions/workflow/status/KB01111/Sideload-Sources/validate-catalog.yml?branch=main&label=catalog%20validated&style=for-the-badge)](https://github.com/KB01111/Sideload-Sources/actions/workflows/validate-catalog.yml)
[![SideStore](https://img.shields.io/badge/SideStore-compatible-0A84FF?style=for-the-badge)](https://sidestore.io)
[![AltStore](https://img.shields.io/badge/AltStore-compatible-111111?style=for-the-badge)](https://altstore.io)
[![GitHub stars](https://img.shields.io/github/stars/KB01111/Sideload-Sources?style=for-the-badge&logo=github)](https://github.com/KB01111/Sideload-Sources/stargazers)

[**Open the catalog site**](https://kb01111.github.io/Sideload-Sources/) · [**Add to SideStore**](sidestore://source?url=https://kb01111.github.io/Sideload-Sources/source.json) · [**Add to AltStore**](altstore://source?url=https://kb01111.github.io/Sideload-Sources/source.json) · [**Submit an app**](https://github.com/KB01111/Sideload-Sources/issues/new?template=submit-app.yml)

</div>

---

## Add the source

Use this URL in **SideStore** or **AltStore**:

```text
https://kb01111.github.io/Sideload-Sources/source.json
```

- **SideStore:** Settings → Sources → Add Source → paste the URL.
- **AltStore:** Sources tab → `+` → paste the URL.
- **On a computer:** open the [catalog site](https://kb01111.github.io/Sideload-Sources/) to search, filter and inspect every listing.

After the catalog updates, refresh the Sources screen and tap **Update** when SideStore/AltStore offers it. The source updates automatically; installing an app is always your choice.

## Why this source

| Principle | What it means |
|---|---|
| **First-party packages** | Every `downloadURL` points at the upstream project's own GitHub Release asset. This repo does not host or repack IPAs. |
| **Metadata from the IPA** | Bundle ID, app version and minimum iOS version are read from the package's `Info.plist`, not guessed from a release tag. |
| **Everything is tracked** | All 55 listings are covered by the scheduled updater, including the original "manual" entries. A changed upstream asset updates the catalog on its own. |
| **Preview builds are labelled** | Alpha, beta, nightly and automated daily builds are clearly marked `PRE-RELEASE` in the source and in the catalog table. |
| **Transparent discovery** | A separate daily workflow can add new apps that meet strict repository, release and IPA checks. Discovery is a heuristic, not a security audit. |
| **Readable source** | `source.json` is plain JSON, the updater is Python, and every change is committed by GitHub Actions so you can inspect the diff. |

## What's inside

- **Emulators and games:** Delta, Provenance, Provenance Alpha, UTM, UTM SE, PPSSPP, Dolphin (Beta), Pocket8, PojavLauncher, Husk, Madeira, Henge.
- **Sideloading and developer tools:** SideStore, AltStore Classic, SideInstaller, Feather, LiveContainer, LBox, StikDebug, Code App, DebToIPA, ModMyIPA, Azula, Roam Control.
- **Media, music, reading and social:** iTorrent, Spotube 5 (Legacy), Spotube 6, Yattee, YouTube mods (YouProEXTRA / YTKACE), TwitchMods, Discord mods (Unbound / KettuTweak), Twitter/X mods (BHTwitter + NeoFreeBird), BHInstagram, FullGram (unofficial Telegram client), Apollo (Patched), Paperback, Breeze, Aidoku, Mirarr, AerioTV, AppDB.
- **System customisation and utilities:** iSH, Cowabunga, Misaka, Reynard Browser, MusicDL, TwinDesk, GuoApp.
- **Automatically discovered:** MusicDL, TwinDesk, Aidoku, Husk, Madeira and GuoApp were added by the daily discovery workflow and are now tracked like every other listing.

> Homebrew, emulator ROMs, IPTV playlists and other media are **not** included. Bring your own legally obtained content.

## Browse every app page

The [catalog site](https://kb01111.github.io/Sideload-Sources/) is searchable, and every listing also has a static page with package details, version history, install steps and a direct link to its upstream release:

- [Browse all 55 apps](https://kb01111.github.io/Sideload-Sources/apps/) — grouped by category.
- [Games & emulators](https://kb01111.github.io/Sideload-Sources/apps/#games) · [Utilities](https://kb01111.github.io/Sideload-Sources/apps/#utilities) · [Developer tools](https://kb01111.github.io/Sideload-Sources/apps/#developer) · [Entertainment](https://kb01111.github.io/Sideload-Sources/apps/#entertainment) · [Music](https://kb01111.github.io/Sideload-Sources/apps/#music) · [Social](https://kb01111.github.io/Sideload-Sources/apps/#social) · [Books & reading](https://kb01111.github.io/Sideload-Sources/apps/#books).
- [Atom feed](https://kb01111.github.io/Sideload-Sources/feed.xml) — new and refreshed listings.
- [`llms.txt`](https://kb01111.github.io/Sideload-Sources/llms.txt) — a compact summary for assistants and crawlers.

## Catalog

The catalog currently contains **55 entries** across seven categories. Everything below is generated from `source.json` by the updater.

<!-- CATALOG:START -->
| App | What it is | Version | Min iOS | Upstream |
|---|---|---|---|---|
| **Games & emulators** | | | | |
| [**Delta**](https://kb01111.github.io/Sideload-Sources/apps/delta.html) | All-in-one retro emulator (NES/SNES/N64/GBA/DS) | `1.6` | 14.0+ | [rileytestut/Delta](https://github.com/rileytestut/Delta/releases) |
| [**Dolphin (Beta)**](https://kb01111.github.io/Sideload-Sources/apps/dolphin-beta.html) | GameCube and Wii emulator — non-jailbroken Patreon beta | `5.0.0b6` | 14.0+ | [OatmealDome/dolphin-ios](https://github.com/OatmealDome/dolphin-ios/releases) |
| [**Husk**](https://kb01111.github.io/Sideload-Sources/apps/husk.html) | Run Android on iOS | `3.4` | 15.5+ | [Leviidev/Husk](https://github.com/Leviidev/Husk/releases) |
| [**Madeira**](https://kb01111.github.io/Sideload-Sources/apps/madeira.html) | Run x86-64 Windows PC games on jailed iOS via FEX-Emu + Wine + DXMT | `0.2.0` | 18.0+ | [willfaust/Madeira](https://github.com/willfaust/Madeira/releases) |
| [**Pocket8**](https://kb01111.github.io/Sideload-Sources/apps/pocket8.html) | Open-source PICO-8 cartridge player for iOS | `1.6.2` | 15.0+ | [jevonlipsey/pico-ios](https://github.com/jevonlipsey/pico-ios/releases) |
| [**PojavLauncher**](https://kb01111.github.io/Sideload-Sources/apps/pojavlauncher.html) | Minecraft: Java Edition on iOS (Swift/ObjC + Java) | `2.2` | 12.2+ | [PojavLauncherTeam/PojavLauncher_iOS](https://github.com/PojavLauncherTeam/PojavLauncher_iOS/releases) |
| [**PPSSPP**](https://kb01111.github.io/Sideload-Sources/apps/ppsspp.html) | PSP emulator (iOS, Android, Desktop) | `20000.1.0` | 15.0+ | [hrydgard/ppsspp](https://github.com/hrydgard/ppsspp/releases) |
| [**Provenance Alpha**](https://kb01111.github.io/Sideload-Sources/apps/provenance-alpha.html) | Preview build of the multi-system emulator frontend | `3.4.0` | 17.0+ | [Provenance-Emu/Provenance](https://github.com/Provenance-Emu/Provenance/releases) |
| [**Provenance**](https://kb01111.github.io/Sideload-Sources/apps/provenance.html) | Multi-system emulator frontend for iOS/tvOS | `3.3.0` | 16.0+ | [Provenance-Emu/Provenance](https://github.com/Provenance-Emu/Provenance/releases) |
| [**S2Arm**](https://kb01111.github.io/Sideload-Sources/apps/s2arm.html) | Run your own Switch games natively on iPhone, iPad, Mac and Android (Beta) | `0.8.3` | 18.0+ | [jhaizhou-ops/S2Arm](https://github.com/jhaizhou-ops/S2Arm/releases) |
| **Utilities** | | | | |
| [**Aidoku**](https://kb01111.github.io/Sideload-Sources/apps/aidoku.html) | Manga reading app for iOS, iPadOS, and macOS | `0.9.1` | 15.0+ | [Aidoku/Aidoku](https://github.com/Aidoku/Aidoku/releases) |
| [**AltStore Classic**](https://kb01111.github.io/Sideload-Sources/apps/altstore-classic.html) | Official AltStore Classic — sideload apps from your iPhone | `2.3.1` | 17.4+ | [altstoreio/AltStore](https://github.com/altstoreio/AltStore/releases) |
| [**AppDB**](https://kb01111.github.io/Sideload-Sources/apps/appdb.html) | Full client for appdb.to — sideloaded apps database | `1.1.6` | 12.0+ | [n3d1117/appdb](https://github.com/n3d1117/appdb/releases) |
| [**Cowabunga**](https://kb01111.github.io/Sideload-Sources/apps/cowabunga.html) | iOS 14-16.1.2 MacDirtyCow toolbox — themes, tweaks, no jailbreak | `10.3.2` | 14.0+ | [leminlimez/Cowabunga](https://github.com/leminlimez/Cowabunga/releases) |
| [**DSH Go**](https://kb01111.github.io/Sideload-Sources/apps/dsh-go.html) | Community-maintained iOS app | `2.1.2` | 15.0+ | [ccch1mneyyy/dsh-Go](https://github.com/ccch1mneyyy/dsh-Go/releases) |
| [**Feather**](https://kb01111.github.io/Sideload-Sources/apps/feather.html) | On-device IPA signer &amp; installer | `2.10.0` | 16.0+ | [claration/feather](https://github.com/claration/feather/releases) |
| [**Flectar Mail**](https://kb01111.github.io/Sideload-Sources/apps/flectar-mail.html) | Built from the ground up for speed | `0.1.0` | 17.0+ | [flectar/mail](https://github.com/flectar/mail/releases) |
| [**GestaltX**](https://kb01111.github.io/Sideload-Sources/apps/gestaltx.html) | An MobileGestalt editor for iOS 27.x, featuring region-code tweaks, device | `1.1.1` | 26.0+ | [huami1314/GestaltX](https://github.com/huami1314/GestaltX/releases) |
| [**GuoApp**](https://kb01111.github.io/Sideload-Sources/apps/guoapp.html) | Community-maintained iOS app | `2.0.6` | 15.5+ | [Xanerix/guoapp](https://github.com/Xanerix/guoapp/releases) |
| [**Henge**](https://kb01111.github.io/Sideload-Sources/apps/henge.html) | Run macOS on iOS and iPadOS | `0.3.0` | 17.0+ | [Leviidev/Henge](https://github.com/Leviidev/Henge/releases) |
| [**IPA Watch**](https://kb01111.github.io/Sideload-Sources/apps/ipa-watch.html) | Track GitHub releases for sideloaded iOS apps | `1.3.6` | 16.0+ | [ahalotaibi/IPA-Watch](https://github.com/ahalotaibi/IPA-Watch/releases) |
| [**iSH**](https://kb01111.github.io/Sideload-Sources/apps/ish.html) | Linux shell on iOS - Alpine via usermode x86 emulation | `1.3.3` | 11.0+ | [ish-app/ish](https://github.com/ish-app/ish/releases) |
| [**iTorrent**](https://kb01111.github.io/Sideload-Sources/apps/itorrent.html) | Torrent client for iOS 16+ | `2.3.0` | 16.0+ | [XITRIX/iTorrent](https://github.com/XITRIX/iTorrent/releases) |
| [**LBox**](https://kb01111.github.io/Sideload-Sources/apps/lbox.html) | SwiftUI repo manager for LiveContainer (NEW 2025) | `1.2` | 17.6+ | [Lolendor/LBox](https://github.com/Lolendor/LBox/releases) |
| [**LiveContainer**](https://kb01111.github.io/Sideload-Sources/apps/livecontainer.html) | Run iOS apps without installing them | `3.8.16` | 15.0+ | [LiveContainer/LiveContainer](https://github.com/LiveContainer/LiveContainer/releases) |
| [**Misaka**](https://kb01111.github.io/Sideload-Sources/apps/misaka.html) | iOS &amp; tvOS customisation for KFD &amp; MDC — successor to Cowabunga | `8.2.4 Beta` | 15.0+ | [straight-tamago/misaka](https://github.com/straight-tamago/misaka/releases) |
| [**ModMyIPA**](https://kb01111.github.io/Sideload-Sources/apps/modmyipa.html) | Duplicate any IPA — install multiple copies side-by-side | `1.0` | 14.0+ | [powenn/ModMyIPA](https://github.com/powenn/ModMyIPA/releases) |
| [**Recon Bolt Revived**](https://kb01111.github.io/Sideload-Sources/apps/recon-bolt-revived.html) | Valorant companion — match stats, MMR, widgets &amp; live lobby | `2.6` | 16.0+ | [TMaume/Recon-Bolt-Revived](https://github.com/TMaume/Recon-Bolt-Revived/releases) |
| [**Reynard Browser**](https://kb01111.github.io/Sideload-Sources/apps/reynard-browser.html) | Gecko-based browser for iOS 13+ | `0.25.1` | 13.0+ | [minh-ton/reynard-browser](https://github.com/minh-ton/reynard-browser/releases) |
| [**SideInstaller**](https://kb01111.github.io/Sideload-Sources/apps/sideinstaller.html) | Install SideStore on iOS 27, fully on-device | `2.5.0` | 17.4+ | [FrizzleM/SideInstaller](https://github.com/FrizzleM/SideInstaller/releases) |
| [**SideStore**](https://kb01111.github.io/Sideload-Sources/apps/sidestore.html) | AltStore fork - no AltServer required | `0.7.0-20260911.328+6032424a` | 15.0+ | [SideStore/SideStore](https://github.com/SideStore/SideStore/releases) |
| [**TwinDesk**](https://kb01111.github.io/Sideload-Sources/apps/twindesk.html) | All your computers and your phone/iPhone, working as one desk. | `3.3.5` | 16.0+ | [InukaAsith/TwinDesk](https://github.com/InukaAsith/TwinDesk/releases) |
| [**UTM SE**](https://kb01111.github.io/Sideload-Sources/apps/utm-se.html) | UTM Slow Edition — no JIT required, App Store compliant | `5.0.9` | 15.0+ | [utmapp/UTM](https://github.com/utmapp/UTM/releases) |
| [**UTM**](https://kb01111.github.io/Sideload-Sources/apps/utm.html) | Virtual machines for iOS &amp; macOS (QEMU) | `5.0.9` | 15.0+ | [utmapp/UTM](https://github.com/utmapp/UTM/releases) |
| **Developer tools** | | | | |
| [**Azula**](https://kb01111.github.io/Sideload-Sources/apps/azula.html) | Inject dylibs into IPAs on-device (SwiftUI + ElleKit) | `1.0` | 14.0+ | [Paisseon/Azula](https://github.com/Paisseon/Azula/releases) |
| [**Code App**](https://kb01111.github.io/Sideload-Sources/apps/code-app.html) | VS Code-style editor, terminal and runtimes for iPad/iPhone | `1.12.4` | 16.0+ | [thebaselab/codeapp](https://github.com/thebaselab/codeapp/releases) |
| [**DebToIPA**](https://kb01111.github.io/Sideload-Sources/apps/debtoipa.html) | Convert .deb tweaks to .ipa on-device (SwiftUI) | `1.0.2` | 15.0+ | [sourcelocation/DebToIPA](https://github.com/sourcelocation/DebToIPA/releases) |
| [**Roam Control**](https://kb01111.github.io/Sideload-Sources/apps/roam-control.html) | Location testing and route simulation for developers | `0.9.9` | 27.0+ | [seanhowarthdev/Roam-Control](https://github.com/seanhowarthdev/Roam-Control/releases) |
| [**StikDebug**](https://kb01111.github.io/Sideload-Sources/apps/stikdebug.html) | On-device debugger &amp; JIT enabler for iOS 17.4+ | `3.4.0` | 17.4+ | [StikDebug/StikDebug](https://github.com/StikDebug/StikDebug/releases) |
| **Entertainment** | | | | |
| [**AerioTV**](https://kb01111.github.io/Sideload-Sources/apps/aeriotv.html) | IPTV player for user-configured servers and playlists | `1.8.45` | 18.0+ | [jonzey231/AerioTV](https://github.com/jonzey231/AerioTV/releases) |
| [**Mirarr**](https://kb01111.github.io/Sideload-Sources/apps/mirarr.html) | FOSS movie &amp; TV app — watch movies and TV shows | `3.3.6` | 13.0+ | [mirarr-app/mirarr](https://github.com/mirarr-app/mirarr/releases) |
| [**MusicDL**](https://kb01111.github.io/Sideload-Sources/apps/musicdl.html) | Multi-source music search and download app | `1.1.11` | 13.0+ | [guohuiyuan/go-music-dl](https://github.com/guohuiyuan/go-music-dl/releases) |
| [**MyDouyin**](https://kb01111.github.io/Sideload-Sources/apps/mydouyin.html) | Community-maintained iOS app | `0.4.6` | 17.0+ | [margbug01/MyDouyin](https://github.com/margbug01/MyDouyin/releases) |
| [**TwitchMods**](https://kb01111.github.io/Sideload-Sources/apps/twitchmods.html) | Unofficial Twitch client modification | `32.5` | 16.4+ | [gunnerkidBT/TwitchAdBlock](https://github.com/gunnerkidBT/TwitchAdBlock/releases) |
| [**Yattee**](https://kb01111.github.io/Sideload-Sources/apps/yattee.html) | Privacy YouTube frontend for iOS/tvOS/macOS (AGPL) | `2.0.0-beta.278` | 18.0+ | [yattee/yattee](https://github.com/yattee/yattee/releases) |
| [**YouProEXTRA / YTKACE**](https://kb01111.github.io/Sideload-Sources/apps/youproextra-ytkace.html) | Modified YouTube builds; choose a compatible version | `21.50.4` | 17.0+ | [mrdrvt99/YouProEXTRA](https://github.com/mrdrvt99/YouProEXTRA/releases) |
| **Music** | | | | |
| [**Spotube 5 (Legacy)**](https://kb01111.github.io/Sideload-Sources/apps/spotube-5-legacy.html) | Open-source music client — legacy 5.x, iOS 14+ | `5.1.2` | 14.0+ | [team-spotube/spotube](https://github.com/team-spotube/spotube/releases) |
| [**Spotube 6**](https://kb01111.github.io/Sideload-Sources/apps/spotube-6.html) | Open-source music client — current 6.x, iOS 18.2+ | `6.2.0` | 15.0+ | [team-spotube/spotube](https://github.com/team-spotube/spotube/releases) |
| **Social** | | | | |
| [**Apollo (Patched)**](https://kb01111.github.io/Sideload-Sources/apps/apollo-patched.html) | Reddit's Apollo — revived with custom API key (tweaked) | `1.15.11-0.1.3` | 15.0+ | [ichitaso/ApolloPatcher](https://github.com/ichitaso/ApolloPatcher/releases) |
| [**BHInstagram**](https://kb01111.github.io/Sideload-Sources/apps/bhinstagram.html) | Modified Instagram with ad blocking and media downloads (tweaked) | `1.2` | 15.1+ | [BandarHL/BHInstagram](https://github.com/BandarHL/BHInstagram/releases) |
| [**Discord Mods (Unbound / KettuTweak)**](https://kb01111.github.io/Sideload-Sources/apps/discord-mods-unbound-kettutweak.html) | Choose a community-modified Discord build | `355.0_1.13.2` | 16.0+ | [marioparaschiv/unbound](https://github.com/marioparaschiv/unbound/releases) |
| [**FullGram**](https://kb01111.github.io/Sideload-Sources/apps/fullgram.html) | Unofficial Telegram client — use a secondary account | `13.3-3861` | 15.0+ | [shermanko/FullGram](https://github.com/shermanko/FullGram/releases) |
| [**Twitter/X Mods (BHTwitter + NeoFreeBird)**](https://kb01111.github.io/Sideload-Sources/apps/twitter-x-mods-bhtwitter-plus-neofreebird.html) | Modified X/Twitter builds with ad blocking and downloads | `6.12.0` | 15.4+ | [NeoFreeBird/app](https://github.com/NeoFreeBird/app/releases) |
| **Books & reading** | | | | |
| [**Breeze**](https://kb01111.github.io/Sideload-Sources/apps/breeze.html) | Flutter manga and comic reader with plugin sources | `3.1.4` | 15.0+ | [breeze-project-org/Breeze](https://github.com/breeze-project-org/Breeze/releases) |
| [**Paperback**](https://kb01111.github.io/Sideload-Sources/apps/paperback.html) | Manga reader — extensions, tracking &amp; downloads | `0.8.11` | 13.0+ | [Paperback-iOS/app](https://github.com/Paperback-iOS/app/releases) |
<!-- CATALOG:END -->

The table is generated from `source.json` by the updater. Each app name links to its static page on the catalog site. If a row looks wrong, the upstream release metadata is the source of truth.

## Find and share the source

The canonical catalog is [kb01111.github.io/Sideload-Sources](https://kb01111.github.io/Sideload-Sources/). The source URL to add in SideStore or AltStore is:

```text
https://kb01111.github.io/Sideload-Sources/source.json
```

If you maintain a SideStore/AltStore directory, community wiki or open-source list, submissions are welcome. [MARKETING.md](MARKETING.md) has the current submission checklist, ready-to-adapt copy, and a list of places this source should **not** be submitted (mirror/rehost sites that repackage IPAs). Nothing here is paid placement; a directory listing is not implied until it is actually published.

## How automatic updates work

The workflow at [`.github/workflows/update-tweaked-apps.yml`](.github/workflows/update-tweaked-apps.yml) runs every six hours, on manual dispatch, and when the tracker configuration changes. For every tracked project it:

1. Reads the upstream GitHub Releases and selects the configured stable or preview channel.
2. Selects the matching IPA asset, avoiding plugins/jailbreak/tvOS variants where needed.
3. Uses HTTP range requests to read the IPA's zip directory and `Info.plist` without downloading the whole package.
4. Verifies the embedded bundle identifier, `CFBundleShortVersionString` and `MinimumOSVersion`.
5. Updates `source.json`, the version history and the generated README table.
6. Commits the result with the `github-actions[bot]` account.

The workflow also preserves version history and removes dead history entries for projects that replace their release assets. If an upstream project disappears or changes its asset naming, the run logs a warning and keeps the rest of the catalog updating instead of failing the whole job.

**SideStore and AltStore still require you to tap Update.** The catalog is refreshed automatically; app installation is never silent.

A separate [validation workflow](.github/workflows/validate-catalog.yml) checks the source structure, duplicate bundle IDs, version ordering and every root download URL on each push and pull request.

## Daily app discovery

[`.github/workflows/discover-trending-apps.yml`](.github/workflows/discover-trending-apps.yml) runs once a day and can be started manually. A candidate must:

- have at least 100 GitHub stars, recent activity and a recognized SPDX license;
- publish a stable GitHub Release with exactly one IPA asset within the last 45 days;
- contain one root app with a valid bundle ID, embedded version and minimum iOS version;
- not duplicate an existing bundle ID, and not use language associated with piracy or paid-feature circumvention.

At most two apps are added per run. Discovery does **not** malware-scan packages and is not an endorsement. Review the upstream repository and release before installing anything.

## Safety and expectations

Sideloading means running software outside the App Store. That carries real trade-offs:

- **Modified clients** such as BHInstagram, TwitchMods, Discord mods, YouTube mods and Twitter/X mods can break when the upstream service changes, and may violate the service's terms. Use a secondary account where possible.
- **FullGram** is an unofficial Telegram client. Telegram's terms may prohibit it, and using it could put your account at risk — use a secondary account. Its plugin engine can run downloaded Lua/Python/Rust code with access to profile, clipboard, chat and network features, so only install plugins you trust. It also sends your numeric Telegram ID and cosmetic settings to a third-party Cloudflare service. Recent builds were not tested on a real iPhone by the developer.
- **Emulators** require your own ROMs. **IPTV and media apps** require your own authorized sources.
- **Preview builds** can be unstable. Check the minimum iOS version in the catalog before installing.
- **No security audit** is implied by inclusion. The catalog verifies package metadata and upstream provenance, not the absence of malicious code.
- **Bundle-ID conflicts:** apps that reuse a stock bundle ID (for example, YouTube, Twitch, Discord, X/Twitter or Instagram) replace the App Store copy and cannot coexist with another copy of that app.

## Contributing

Found a broken link or a great open-source iOS app that publishes its own IPA on GitHub Releases?

- [Submit an app](https://github.com/KB01111/Sideload-Sources/issues/new?template=submit-app.yml)
- [Report a broken listing](https://github.com/KB01111/Sideload-Sources/issues/new?template=broken-link.yml)
- [Open a pull request](https://github.com/KB01111/Sideload-Sources/pulls)

Please include the upstream repository, the release page, the exact IPA asset and (if known) the bundle ID and minimum iOS version. Apps that only distribute through TestFlight, the App Store or a third-party mirror are out of scope.

After changing `source.json` or the tracker config, run `python scripts/catalog_docs.py` to regenerate the README table, app pages, sitemap, feed and `llms.txt`. The validation workflow checks that those generated files are in sync.

See [MARKETING.md](MARKETING.md) for directory submissions, community posts and SEO maintenance notes.

## Star this repo

If this source saved you a search, a broken download or a sketchy mirror, a star helps other people find it:

[![Star Kevin's GitHub Sideload Source](https://img.shields.io/github/stars/KB01111/Sideload-Sources?style=social)](https://github.com/KB01111/Sideload-Sources/stargazers)

[![Star History Chart](https://api.star-history.com/svg?repos=KB01111/Sideload-Sources&type=Date)](https://star-history.com/#KB01111/Sideload-Sources&Date)

## License

The catalog tooling, documentation and generated metadata in this repository are released under the [MIT License](LICENSE). App packages remain the property of their upstream authors and are governed by their own licenses. This project is not affiliated with Apple, SideStore, AltStore, or any app vendor.

<!-- seo-state:8c5f61a5360f1944 -->
