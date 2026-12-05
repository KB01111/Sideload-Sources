# Marketing and discovery

This is the maintainer's playbook for getting the source in front of people who already use SideStore or AltStore — without spam, vote manipulation, or pretending to be an independent recommendation.

## Positioning

**One sentence:** A GitHub-native SideStore/AltStore source with 48 sideloadable iOS apps, where every IPA links to the developer's own GitHub Release, updated every six hours, with no repacks or mystery mirrors.

**Short version:** 48 iOS apps. Every IPA comes straight from the upstream GitHub Release.

**What to emphasize:**

- First-party packages: the download URL is the upstream project's own release asset.
- Metadata read from the IPA: bundle ID, version and minimum iOS, not guessed from a tag.
- Preview builds are labelled.
- The catalog, updater and generated pages are open source and inspectable.
- No account is required to browse.

**What not to claim:**

- "The best source" or "the safest source" — inclusion is not a malware scan.
- "All apps" or "every sideloadable app" — the catalog is curated and incomplete.
- "Free paid apps", "premium unlocked" or anything that sounds like piracy.
- That a directory, subreddit or Discord has endorsed the source. Only say "listed on X" after the listing is actually live.

## Canonical links

| Purpose | URL |
|---|---|
| Catalog site | https://kb01111.github.io/Sideload-Sources/ |
| All app pages | https://kb01111.github.io/Sideload-Sources/apps/ |
| SideStore/AltStore source | https://kb01111.github.io/Sideload-Sources/source.json |
| Atom feed | https://kb01111.github.io/Sideload-Sources/feed.xml |
| LLM/crawler summary | https://kb01111.github.io/Sideload-Sources/llms.txt |
| GitHub repository | https://github.com/KB01111/Sideload-Sources |
| Submit an app | https://github.com/KB01111/Sideload-Sources/issues/new?template=submit-app.yml |

Use the catalog site as the link in posts, not the raw `source.json`, unless the audience specifically needs the feed URL.

## Submission priority

1. **`victordedomenico/awesome-altstore`** — the most relevant open source directory of AltStore/SideStore sources. Submit one line in the Sources section, alphabetically by URL.
2. **GitHub repository metadata** — description, homepage and topics. This is immediate and helps GitHub search. Topics: `sidestore`, `altstore`, `sideloading`, `ios`, `ipa`, `github-releases`, `altstore-source`, `sidestore-source`, `tweaked-apps`, `ios-emulators`.
3. **Reddit communities** — r/sideloaded, r/AltStore and r/SideStore. Read each community's current self-promotion rules first. Post as the maintainer, answer questions, and do not cross-post the identical text in one day.
4. **SideStore Discord** — share in the community/source-sharing channel if one exists. Ask a moderator before posting a link.
5. **Directories and wikis that accept source submissions** — only if they list external sources rather than rehosting IPAs.
6. **Backlinks from relevant project docs** — only when the project already has a "sources" or "community" section. Do not open unrelated issues or PRs just to add a link.

## Directory status

| Place | Status | Notes |
|---|---|---|
| `victordedomenico/awesome-altstore` | [PR #17 open](https://github.com/victordedomenico/awesome-altstore/pull/17) | Adds one Sources line; format is one source per line, alphabetized by URL. |
| `zKevinLy/aiostore` | [PR #2 open](https://github.com/zKevinLy/aiostore/pull/2) | Adds an external source entry. Their workflow re-mirrors the JSON into `sources/` and merges it into `store.json`; it does not rehost the IPAs. |
| `luh-99/SideStoreAndAltStore-Sources` | [PR #2 open](https://github.com/luh-99/SideStoreAndAltStore-Sources/pull/2) | README link only. The repo asks for PRs but is not actively maintained. |
| `CaseyCZ/iOS-Hub` | [PR #5 open](https://github.com/CaseyCZ/iOS-Hub/pull/5) | Adds a `public-metadata` registry entry and matching compliance row. The catalog checks source availability every six hours and does not rehost IPAs. |
| `SideStore/default-sources` | Not submitted | Official in-app recommended-sources list. It is curated by SideTeam and this catalog contains modified clients, so it is not an appropriate unsolicited submission. |
| GitHub topics and repo description | Updated 2026-12-05 | Description says 48 apps; topics include `sidestore-source`, `altstore-source`, `tweaked-apps` and `ios-emulators`. |
| r/sideloaded | Draft ready | Check the current rules and use the maintainer disclosure. |
| r/AltStore | Draft ready | Smaller audience; focus on the source, not on modified clients. |
| r/SideStore | Draft ready | Same disclosure; do not imply SideStore endorsement. |
| SideStore Discord | Draft ready | Ask a moderator first. |
| `bebound/AltGallery` | Not applicable | It indexes individual apps, not external sources. |
| `M1noa/Sideload-Tools` | Do not submit | It downloads and re-hosts IPAs, which conflicts with this catalog's no-repack principle. |
| `QuarkSources/quarksources.github.io` | Skip | Archived. |
| `SideStore/Community-Source` | Not applicable | It is an app catalog, not a directory of sources. |

## Ready-to-use copy

### awesome-altstore PR

**Title:** Add Kevin's GitHub Sideload Source

**Body:**

> This adds [Kevin's GitHub Sideload Source](https://kb01111.github.io/Sideload-Sources/) to the Sources section.
>
> - 48 sideloadable iOS apps across emulators, utilities, developer tools, media, music, social and reading.
> - Every `downloadURL` points at the upstream project's own GitHub Releases asset. The project does not host or repack IPAs.
> - The catalog is refreshed by a scheduled GitHub Action every six hours, and preview/nightly builds are labelled.
> - Source URL: `https://kb01111.github.io/Sideload-Sources/source.json`
>
> I maintain the source. Happy to adjust the description or formatting to match the list's conventions.

**Line:**

```markdown
- [kb01111.github.io/Sideload-Sources](https://kb01111.github.io/Sideload-Sources/) — **Kevin's GitHub Sideload Source** : 48 direct upstream GitHub Release IPAs for SideStore/AltStore — emulators, open-source apps, tweaked clients and developer tools, auto-updated every six hours.
```

Insert the line alphabetically by URL in the Sources section. Do not add it to the apps section.

### Reddit — r/sideloaded

**Title:** I maintain a GitHub-native SideStore/AltStore source — every IPA links to the upstream release (48 apps)

**Body:**

> I got tired of source lists where the download link goes to a repack or a mystery mirror, so I built one that only links to the developer's own GitHub Release asset.
>
> **What it is:** [Kevin's GitHub Sideload Source](https://kb01111.github.io/Sideload-Sources/) — 48 iOS apps across emulators, utilities, developer tools, media, music, social and reading.
>
> - Every IPA comes directly from the upstream GitHub Release. The repo hosts metadata, not packages.
> - Bundle ID, version and minimum iOS are read from the IPA's `Info.plist`.
> - The catalog is refreshed every six hours; preview/nightly builds are labelled.
> - No account is required to browse. Source URL: `https://kb01111.github.io/Sideload-Sources/source.json`
>
> It is not a malware scan and inclusion is not an endorsement — modified clients and emulators still need their own caveats. I maintain the project, so feedback and broken-link reports are welcome. If this isn't allowed here, mods can remove it.

### Reddit — r/AltStore

**Title:** A source with 48 apps that only links to upstream GitHub Releases

**Body:**

> I maintain [Kevin's GitHub Sideload Source](https://kb01111.github.io/Sideload-Sources/), a SideStore/AltStore source focused on provenance. Every listing's `downloadURL` is the upstream project's own GitHub Releases asset — no repacks, no mirrors.
>
> There are 48 apps: emulators, utilities, developer tools, media and reading apps. The catalog is auto-updated every six hours, and alpha/beta/nightly builds are marked as previews.
>
> Source: `https://kb01111.github.io/Sideload-Sources/source.json`
>
> I am the maintainer. It is a curated catalog, not a guarantee that every app is safe; review the upstream project before installing.

### Reddit — r/SideStore

**Title:** A SideStore source focused on first-party GitHub Release IPAs

**Body:**

> Sharing a source I maintain: [Kevin's GitHub Sideload Source](https://kb01111.github.io/Sideload-Sources/).
>
> It has 48 apps and every download points to the developer's own GitHub Release. The catalog is refreshed every six hours, and preview builds are labelled. The source URL is `https://kb01111.github.io/Sideload-Sources/source.json`.
>
> I maintain it, so it is not an independent recommendation. Broken links and app suggestions can go through the repo's issue templates.

### SideStore Discord

> Hi — I maintain a SideStore/AltStore source called Kevin's GitHub Sideload Source. It has 48 apps and every IPA links to the upstream developer's GitHub Release, with no repacks or mirrors. The catalog is auto-updated every six hours and preview builds are labelled. Source: https://kb01111.github.io/Sideload-Sources/source.json — is there a source-sharing channel where this would be appropriate? I'm happy to answer questions or fix formatting.

Ask a moderator first. Do not post the same message in multiple channels.

### Short blurb for a profile, README or directory

> **Kevin's GitHub Sideload Source** — 48 sideloadable iOS apps for SideStore/AltStore. Every IPA links to the developer's own GitHub Release; no repacks, no mirrors. Auto-updated every six hours. https://kb01111.github.io/Sideload-Sources/

## Do not submit here

- Sites that download, re-host or repackage IPAs, or that exist to distribute paid apps for free.
- "All sources" aggregators that merge catalogs and upload their own copies of IPAs.
- Anywhere that requires vote manipulation, fake accounts or undisclosed promotion.
- Unrelated GitHub issues/PRs. A link belongs only in a section that already lists sources.

## SEO and indexing

The site is generated as static HTML so crawlers do not need JavaScript:

- `index.html` has a `WebSite` + `SearchAction` and `FAQPage` JSON-LD, canonical, Open Graph and Twitter metadata.
- `apps/<slug>.html` has a unique title, description, canonical, `SoftwareApplication` + `BreadcrumbList` JSON-LD, install steps, metadata and version history.
- `apps/index.html` is a crawlable hub grouped by category with an `ItemList`.
- `sitemap.xml` lists the homepage, app hub, every app page, `source.json`, `feed.xml` and `llms.txt`.
- `feed.xml` is an Atom feed for catalog news.
- `llms.txt` gives assistants a compact, link-rich summary.
- `robots.txt` allows crawling and points at the sitemap.
- `?q=` deep links make the sitelinks search box work and give people a shareable filtered URL.
- IndexNow can be submitted with `python scripts/ping_indexnow.py` after a deploy; the verification key is in the repository root.

### One-time manual setup

1. Add the site to [Google Search Console](https://search.google.com/search-console) and submit `https://kb01111.github.io/Sideload-Sources/sitemap.xml`.
2. Add it to [Bing Webmaster Tools](https://www.bing.com/webmasters) and submit the same sitemap.
3. Use each console's URL inspection / request-indexing tool for the homepage and the app hub after the first deploy.
4. Set the GitHub repository description and homepage, and add the topics listed above.
5. After an awesome-list PR merges, update the "Directory status" table here and the "Find and share the source" section in `README.md`.

### Ongoing checks

- After adding an app, run `python scripts/catalog_docs.py` and commit the generated pages. The scheduled updater stages generated files for its own commit automatically.
- Check Search Console for crawl errors and queries that deserve a dedicated page or FAQ entry.
- Once a month, spot-check a few app pages for stale metadata and run `python scripts/validate_catalog.py --check-links`.
- Keep directory copy honest when the app count changes; the generated pages update automatically, but hand-written posts do not.
- Track GitHub stars, repository traffic and search impressions together. A spike in stars without referrals usually means a listing went live; add it to the status table.

## Submission log

| Date | Place | URL | Status |
|---|---|---|---|
| 2026-12-05 | `awesome-altstore` | https://github.com/victordedomenico/awesome-altstore/pull/17 | Open |
| 2026-12-05 | `zKevinLy/aiostore` | https://github.com/zKevinLy/aiostore/pull/2 | Open |
| 2026-12-05 | `luh-99/SideStoreAndAltStore-Sources` | https://github.com/luh-99/SideStoreAndAltStore-Sources/pull/2 | Open |
| 2026-12-05 | `CaseyCZ/iOS-Hub` | https://github.com/CaseyCZ/iOS-Hub/pull/5 | Open |
| 2026-12-05 | GitHub repository topics | Repository settings | Done |
| — | Reddit / Discord | Copy above | Not posted yet |
