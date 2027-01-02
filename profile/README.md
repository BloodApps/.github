<p align="center">
  <img src="https://raw.githubusercontent.com/BloodApps/BloodApps.github.io/main/logo/logo.png" width="96" alt="BloodApps logo">
</p>

<h1 align="center">BloodApps</h1>

<p align="center">
  Free, open source desktop apps written in the <a href="https://blood-lang.org/">Blood</a> programming language. BloodCode is still moving there.<br>
  Anyone can use them, test them and help build them.
</p>

<p align="center">
  <a href="https://bloodapps.org/">Website</a> ·
  <a href="https://github.com/orgs/BloodApps/projects/1">Project board</a> ·
  <a href="https://github.com/orgs/BloodApps/discussions">Discussions</a> ·
  <a href="https://github.com/BloodApps/.github/wiki">Wiki</a> ·
  <a href="#join-in">Join in</a>
</p>

<p align="center">
  <a href="https://github.com/BloodApps/BloodLabel">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/BloodApps/BloodLabel/main/site/dark.png">
      <img src="https://raw.githubusercontent.com/BloodApps/BloodLabel/main/site/light.png" width="760" alt="The BloodLabel window with four invented example bands">
    </picture>
  </a>
  <br>
  <sub>BloodLabel, an app written in Blood, with invented example bands</sub>
</p>

> [!NOTE]
> BloodApps is young. There are no ready installers yet, so you build the apps from source.

## Apps you can try

| App | What it does | Runs on | Start |
|-----|--------------|---------|-------|
| **[BloodLabel](https://github.com/BloodApps/BloodLabel)** | Run a small record label of your own: manage bands, keep and play their songs, and connect your Suno account. Making songs in the app is planned. [Website](https://bloodlabel.bloodapps.org/) | Linux | [Build](https://github.com/BloodApps/BloodLabel#build), or [install on Arch](https://github.com/BloodApps/BloodLabel#install) |
| **[BloodModels](https://github.com/BloodApps/BloodModels)** | Deploy, stop and chat with your own AI models on Modal. Running a model costs money on your Modal account. [Website](https://bloodmodels.bloodapps.org/) | Linux | [Install](https://github.com/BloodApps/BloodModels#install) |
| **[BloodCode](https://github.com/BloodApps/BloodCode)** | Run large AI models on your own PC, built for graphics cards with 8 GB. Based on [LocalMaxxer](https://github.com/LocalMaxxer/LocalMaxxer). [Website](https://bloodcode.bloodapps.org/) | Windows, Linux, macOS | [Install](https://github.com/BloodApps/BloodCode#install) |

Our apps are free. Services they connect to, such as Modal and Suno, have their own prices.

## Packages for Blood developers

| Package | What it gives you | Status |
|---------|-------------------|--------|
| **[BloodTheme](https://github.com/BloodApps/BloodTheme)** | Seven themes in dark and light, plus ready controls for Blood's window library. [See them live](https://bloodtheme.bloodapps.org/) | [Released](https://github.com/BloodApps/BloodTheme/releases/latest) |
| **[BloodNative](https://github.com/BloodApps/BloodNative)** | Meant to give apps one way to use sound, secret storage, the browser, files and folders on desktop and phone. [Website](https://bloodnative.bloodapps.org/) | Just started: it only reads the system language, on Android and iOS |

<details>
<summary><b>Add BloodTheme to your app</b></summary>

<br>

Run this in the folder of your `package.blood`. v0.4.0 needs Blood 0.0.30:

```sh
blood pkg add https://github.com/BloodApps/BloodTheme.git --rev 4ea2f837972693f687fbd147160ce11bdb9045f2 --path theme
```

Then use a theme in your code:

```blood
let themes = theme.all()                 // for the settings
let palette = theme.find("oxygen").light // the chosen one
let accent = theme.hex(palette.accent)   // "#0b62a8"
```

This adds the themes. The controls come with the window library, see [Controls](https://github.com/BloodApps/BloodTheme#controls).

The [full guide](https://github.com/BloodApps/BloodTheme#add-it-to-an-app) explains the rest. For websites there is also a [CSS version](https://github.com/BloodApps/BloodTheme#without-blood).

</details>

## Built in Blood

[Blood](https://blood-lang.org/) ([source](https://github.com/anomalyco/blood)) is a memory-safe programming language with no garbage collector and its own native UI library. It is still early pre-alpha, so each app written in it pins the version it is built with.

BloodCode is the exception for now: it is written in TypeScript and Rust, and a rewrite in Blood is planned.

## What comes next

| App | What it will do | Status |
|-----|-----------------|--------|
| [BloodBridge](https://github.com/BloodApps/BloodBridge) | Keep the account, API keys and connectors of the Blood apps in one place | The window and background service exist, the features are still to come. [Website](https://bloodbridge.bloodapps.org/) |
| [BloodMusic](https://github.com/BloodApps/BloodMusic) | Make beats, layer samples, play plugins and mix a song. [Website](https://bloodmusic.bloodapps.org/) | Designed, not built yet |
| [BloodStudio](https://github.com/BloodApps/BloodStudio) | Guide you through planning and building your own app with AI. [Website](https://bloodstudio.bloodapps.org/) | [Idea](https://github.com/BloodApps/BloodStudio/issues/1) |

<details>
<summary>More ideas</summary>

<br>

| Idea | What it would do |
|------|------------------|
| [BloodStore](https://github.com/BloodApps/BloodApps.github.io/issues/27) | An app store for checked apps. [Website](https://bloodstore.bloodapps.org/) |
| [BloodVM](https://github.com/BloodApps/BloodApps.github.io/issues/35) | Virtual machines for Windows, macOS, Linux and Android. [Website](https://bloodvm.bloodapps.org/) |
| [BloodMail](https://github.com/BloodApps/BloodApps.github.io/issues/36) | Receive and write email. [Website](https://bloodmail.bloodapps.org/) |
| [BloodOffice](https://github.com/BloodApps/BloodApps.github.io/issues/37) | Documents, tables and slides. [Website](https://bloodoffice.bloodapps.org/) |

Other ideas are collected in [one issue](https://github.com/BloodApps/BloodApps.github.io/issues/29).

</details>

## Join in

You need no invitation and no membership to test an app, improve the documentation or write code.

1. Pick an issue: [good first issues](https://github.com/search?q=org%3ABloodApps+label%3A%22good+first+issue%22+state%3Aopen&type=issues), [help wanted](https://github.com/search?q=org%3ABloodApps+label%3A%22help+wanted%22+state%3Aopen&type=issues), or anything marked Todo on the [project board](https://github.com/orgs/BloodApps/projects/1).
2. Comment on it, so that nobody does the same work twice, and wait until it is Todo or a maintainer agrees.
3. Open a pull request that links the issue. Every pull request needs one, so read the [contributing guide](https://github.com/BloodApps/.github/blob/main/CONTRIBUTING.md) first.

You can also [ask a question](https://github.com/orgs/BloodApps/discussions), [suggest an app](https://github.com/BloodApps/BloodApps.github.io/issues/new?template=app-idea.yml) or [ask to become a member](https://github.com/BloodApps/BloodApps.github.io/issues/new?template=join.yml).

## How we work

- The [guidelines](https://github.com/BloodApps/BloodApps.github.io/blob/main/GUIDELINES.md) apply to every app. Security comes before features, and private data never goes into a repository.
- The [Code of Conduct](https://github.com/BloodApps/BloodCode/blob/main/CODE_OF_CONDUCT.md) applies everywhere.
- [BloodFlow](https://github.com/BloodApps/BloodFlow) holds the shared instructions for the AI coding agents we work with.
- Please report security problems privately with **Report a vulnerability** on the Security tab of the repository, never in a public issue.

The code of the apps and packages is under the MIT license. Fonts and other third-party parts have their own licenses; each repository has the details.
