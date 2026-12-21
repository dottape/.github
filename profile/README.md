# DotTape

[![Find DotTape on Product Hunt](https://www.producthunt.com/widgets/embed-image/v1/featured.svg?post_id=1363658&theme=light)](https://www.producthunt.com/products/dottape)

**One story. Two sides.** When there are four minutes left on a tape and two songs you love, which one gets the last word?

DotTape is an independent project developing `.tape`, a portable format for music in sequence. An artist can build an album around the turn from A to B. A curator can send someone a mixtape that opens offline.

[![C30, C60 and C90 tape lengths with 15, 30 and 45 minutes on each side](https://raw.githubusercontent.com/dottape/.github/main/profile/side-lengths.svg)](https://dottape.dev/playground/?example=illustrated)

## Make one, play one, build a reader

| Start here | What you can do |
| --- | --- |
| [Studio](https://studio.dottape.dev/) | Arrange tracks on two sides and export a file on your device. |
| [Playground](https://dottape.dev/playground/?example=illustrated) | Inspect a tape, unfold its booklet and check the archive. |
| [Unstream Web](https://unstream.app/) | Listen to a demo or open a local file in the first compatible player. |
| [Format repository](https://github.com/dottape/dottape.dev) | Implement the [v0.1 draft](https://dottape.dev/spec/v0.1/) or test [v0.2 portable-alpha1](https://dottape.dev/spec/v0.2/), the experimental FLAC and Opus profile. |
| [Cloudflare node template](https://github.com/dottape/node-cloudflare) | Run a replica for public releases. Admission to the pilot is separate. |

## Build an app with DotTape

[Unstream](https://unstream.app/) developed and maintains these five open-source kits for DotTape. All five are available under Apache 2.0. You can read a local tape without an account or the Unstream player.

| Kit | What it does |
| --- | --- |
| [TapeKit for Swift](https://github.com/dottape/tapekit-swift) | Read both sides and extract audio and artwork on iOS and macOS. |
| [TapeKit for Kotlin](https://github.com/dottape/tapekit-kotlin) | Read the v0.1 PCM subset on Android, including side timing and booklet artwork. |
| [TapeKit for JavaScript and TypeScript](https://github.com/dottape/tapekit-js) | Validate a local archive and access the audio and artwork as bytes. |
| [TapeKit for Qt](https://github.com/dottape/tapekit-qt) | Import tapes on Windows and Linux from C++ using the JavaScript reader offline. |
| [Account Kit](https://github.com/dottape/account-kit) | Add optional .tape sign-in and registration with OAuth and PKCE in Swift, Kotlin, Qt or TypeScript. |

## How a tape travels

```mermaid
flowchart LR
  A["Studio or another editor"] --> B["Local .tape"]
  B --> C["Compatible player"]
  D["Approved public demos"] --> E["Verified replicas"]
  E --> F["Download a copy"]
  F --> C
```

Most tapes can stay on your device. Only the approved demos appear in the [catalog](https://registry.dottape.dev/). [Network](https://network.dottape.dev/) shows which replicas can serve them. [Open Analytics Live](https://stats.dottape.dev/) separates consented plays by player from complete downloads by node. See the [privacy notice](https://dottape.dev/privacy/).

## Shape the draft

Read the [manifesto](https://dottape.dev/manifesto/), [roadmap](https://dottape.dev/roadmap/) and [governance](https://dottape.dev/governance/). Bring a listening note, a rights question or a small test case to [DotTape Community](https://dottape.dev/community/) or [GitHub Discussions](https://github.com/dottape/dottape.dev/discussions). The draft is open for public review. Licensing for the format repository and its documentation is still under discussion.

[English](https://dottape.dev/?lang=en) · [Italiano](https://dottape.dev/it/) · [Français](https://dottape.dev/fr/) · [Español](https://dottape.dev/es/) · [For agents](https://dottape.dev/llms.txt)

Created by [Walter Franchetti](https://github.com/frnwtr) · [Contributors](https://dottape.dev/contributors/) · Made with love for music
