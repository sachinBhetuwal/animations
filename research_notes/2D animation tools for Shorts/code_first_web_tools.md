# Code-first web animation frameworks for polished 2D explainer Shorts (2025-2026)

Scope: Motion Canvas, Remotion, Revideo, PixiJS/Three.js + headless capture, Theatre.js, Manim Community (baseline). Target: 70 s 9:16 Shorts, 720x1280@30, Fedora, headless, all code written by an AI agent. Research date 2026-11-29. Search budget was tight (about 15 calls); unsourced items are kept under Inferences/Gaps.

## Maintenance, maturity, community, licence

### Takeaway
Remotion is the only option here that is clearly active, well funded and built around AI agents (76k stars, official Claude Code skills, a 5.0 renderer). It is free for a solo creator. Motion Canvas has not had a stable release since Dec 2024. Revideo's open-source repo now lags its company's private work. Theatre.js has moved development to a private repo and looks dormant. Manim CE is mature (43k stars) but sits in the same category as the ManimGX setup already in use.

### Cited Findings
- **Remotion licence:** free for individuals "whether for personal or commercial use", for teams of up to 3, and for one-person companies. Companies above that pay $25/month per seat ("Creators") or $0.01 per render with a $100/month minimum ("Automators"). Enterprise starts at $500/month. Studio previews are not billed as renders. — [Remotion License FAQ](https://www.remotion.dev/docs/license/faq); [LICENSE.md](https://unpkg.com/remotion@4.0.524/LICENSE.md)
- **Remotion size:** about 76.4k GitHub stars. — [GitHub remotion-dev/remotion](https://github.com/remotion-dev/remotion)
- **Remotion and AI agents:** official "Agent Skills" (`npx skills add remotion-dev/skills`) plus a Claude Code plugin, launched January 2026. One secondary report puts installs at 150K in 8 weeks, the top video skill on skills.sh (unverified figure). — [Remotion docs: AI skills](https://www.remotion.dev/docs/ai/skills); [ngram report](https://www.ngram.com/industry-news/remotion-skills-sh-ai-video-creation); [Tella guide](https://www.tella.com/blog/how-to-use-remotion-agent-skills-with-claude-code)
- **Motion Canvas releases:** the latest stable is v3.17.2 (14 Dec 2024), followed by v3.18.0-alpha.0 (Feb 2025). No later release is listed. — [GitHub releases](https://github.com/motion-canvas/motion-canvas/releases)
- **Motion Canvas size and licence:** about 15.3k stars and 574 forks (undated cache). There was a community discussion about switching to GPL. — [GitHub org](https://www.GitHub.com/motion-canvas); [Discussion #1015](https://github.com/orgs/motion-canvas/discussions/1015)
- **Revideo:** a fork of Motion Canvas, MIT-licensed, and "the engine behind" Midrender (YC). It offers headless `renderVideo()` and frame-accurate `<Audio/>`/`<Video/>`. One listing says the team now works mainly on Midrender and that engine changes have not been pushed to the open repo. The SaaS template repo is marked unmaintained. — [Revideo README](https://raw.githubusercontent.com/midrender/revideo/main/README.md); [webfolio listing](https://www.webfolio.to/tools/revideo); [YC Midrender](https://www.ycombinator.com/companies/midrender)
- **Theatre.js:** its README says development "temporarily moved to a private repo". A mirror shows the last commit in Apr 2024, and an awesome-list files it under "Legacy & Inactive". — [GitHub theatre-js](https://github.com/theatre-js/theatre); [ecosyste.ms](https://awesome.ecosyste.ms/projects/github.com%2Ftheatre-js%2Ftheatre)
- **Manim Community:** about 43.1k stars. — [GitHub ManimCommunity/manim](https://github.com/ManimCommunity/manim)

### Inferences
- For a solo creator Remotion costs nothing. The paid-licence risk only appears if the channel becomes a company with 4 or more people.
- Building on Motion Canvas or Revideo today means betting on a stalled upstream. Theatre.js should be treated as a keyframe-editing library only, not a renderer, and as unmaintained.

### Gaps
- I found no exact 2025-2026 release dates for Remotion or Manim CE. The GitHub pages I fetched did not show them.

## Visual ceiling and standout explainer work

### Takeaway
I found no evidence that Kurzgesagt-tier work is made with any of these tools. Kurzgesagt uses vector illustration in Adobe tools. These frameworks reach "clean motion-graphics" quality on their own. Illustrated quality comes from the assets (SVG art, Lottie, Rive) that the framework plays back.

### Cited Findings
- Kurzgesagt's own process page describes vector and pixel illustration, with no code tools mentioned. Its tutorials teach After Effects. — [Kurzgesagt process](https://kurzgesagt.org/youtube/); [Skillshare class](https://www.skillshare.com/classes/Motion-Graphics-with-Kurzgesagt-%E2%80%93-Part-1/631970755)
- Third-party coverage describes Remotion plus AI as "programmatic, motion-graphics-style video", not illustrated or photoreal. — [startuphub.ai](https://www.startuphub.ai/ai-news/general/2026/remotion-ai-video-makes-production-code-from-plain-prompts)
- Rive's community has a "Kurzgesagt animation style" file, a possible source of rigged, illustrated assets. — [Rive community](https://rive.app/community/1526-2973-kurzgesagt-animation-style)

### Inferences
- The look will be capped by the illustration assets and the shader work, not by which framework is chosen.

### Gaps
- I did not find a showcase of well-known explainer channels for any of the tools. Motion Canvas is widely linked to the creator aarthificial's own dev videos, but I did not verify this in this session.

## Effects (gradients, glow, blur, shadows, shaders)

### Takeaway
Remotion can use anything a browser can draw: CSS filters and gradients, SVG filters, canvas, WebGL/WebGPU, and Three.js through `@remotion/three`. PixiJS has the richest set of ready-made 2D filters (`pixi-filters` v6 for PixiJS v8: glow, bloom, advanced-bloom and more). These can be embedded inside a Remotion canvas or captured on their own.

### Cited Findings
- `@remotion/three` renders React Three Fiber scenes inside a composition. — [Remotion API overview](https://www.remotion.dev/api); [components](https://www.remotion.dev/docs/components)
- Remotion 5.0 turns on WebGL/WebGPU automatically and falls back to software rendering otherwise. 4.x needs `--gl=angle`. On a Linux GPU, `angle-egl` with chrome-for-testing is recommended. ANGLE has a small memory leak, so long GPU renders should be split into parts. — [Remotion gl options](https://www.remotion.dev/docs/gl-options); [Remotion GPU](https://www.remotion.dev/docs/gpu)
- `pixi-filters` v6 targets PixiJS v8 and imports each filter from `pixi-filters/glow`, `/bloom` or `/advanced-bloom`. Every filter adds a framebuffer pass, which costs speed. — [pixijs/filters releases](https://www.github.com/pixijs/filters/releases); [PixiJS filters guide](https://pixijs.com/8.x/guides/components/filters.md)

### Inferences
- Bloom and glow in Remotion: either CSS `filter: drop-shadow/blur` (cheap, limited) or a PixiJS/Three.js canvas driven by `useCurrentFrame()` (full shader control).

### Gaps
- I could not confirm the details of Motion Canvas's built-in filters and shader support in this session. My memory says nodes have `filters` (blur, brightness and so on) and that later 3.x added custom GLSL shaders, but this is unverified.

## ~80 simulation-driven characters, character rigs (Spine/Rive/Lottie/sprites)

### Takeaway
Remotion has official Lottie and Rive packages, so rigged, illustrated characters can be played frame-accurately. For about 80 animated agents from a simulation, the robust pattern is to precompute the simulation to JSON and render it with a PixiJS or Three.js canvas inside Remotion, keyed to the frame number. DOM/SVG with 80 animated nodes also works but is slower per frame.

### Cited Findings
- `@remotion/lottie` plays After Effects/Lottie animations. `@remotion/rive` embeds Rive animations. — [Remotion API overview](https://www.remotion.dev/api)

### Inferences
- PixiJS sprite batching handles thousands of sprites in real time, so 80 is trivial. In offline capture, filters are the cost, not the sprite count.
- Spine has an official pixi-spine runtime, a likely route through PixiJS. Not verified here.

### Gaps
- I found no benchmarks for Remotion or Motion Canvas with many animated characters, and nothing on Spine support in Motion Canvas or Revideo.

## Camera, audio/voice sync, captions

### Takeaway
Remotion ships `@remotion/captions`, including a TikTok-style word-grouping helper, which fits the Shorts caption style. Frame-based composition makes it simple to sync to precomputed voice word timings. A camera is done by transforming a parent container, or with a real camera in Three.js.

### Cited Findings
- `@remotion/captions` (from v4.0.216) can import SRT/VTT, transcribe, display, and export. `createTikTokStyleCaptions()` groups words by `combineTokensWithinMilliseconds`. — [Remotion captions docs](https://remotion.dev/docs/captions/)
- Revideo's `<Audio/>` gives frame-accurate sync. — [Revideo README](https://raw.githubusercontent.com/midrender/revideo/main/README.md)

### Gaps
- I did not research Motion Canvas's camera node or its audio waveform track in this session.

## Headless Linux rendering, speed, determinism

### Takeaway
Remotion renders headless with Chromium on Linux and outputs through its bundled ffmpeg. By default it runs Chromium single-process on Linux. `--enable-multiprocess-on-linux` speeds rendering up. Rendering is deterministic as long as every animation is a pure function of the frame number.

### Cited Findings
- Remotion starts Chromium with `--single-process` on Linux, which can slow rendering when concurrency is high. The `enable-multiprocess-on-linux` option is faster but may break on some distros. `npx remotion gpu` tests the GL backends. — [Remotion: multiple cores on Linux](https://www.remotion.dev/docs/miscellaneous/linux-single-process); [Remotion GPU CLI](https://www.remotion.dev/docs/cli/gpu)
- Revideo renders anywhere Node and a headless browser run. — [Revideo README](https://raw.githubusercontent.com/midrender/revideo/main/README.md)

### Inferences
- A raw PixiJS/Three.js page captured with Puppeteer needs a custom fixed-timestep clock and frame stepping, which is essentially rebuilding Remotion. Use Remotion as the harness instead.

### Gaps
- I have no measured render speed for 720x1280@30 on this hardware. A 70-s test render is needed.

## Suitability for an AI agent writing all the code

### Takeaway
Remotion fits an agent best. It is declarative React/TypeScript where frame equals state, which is large in training data, and it has official agent skills. Motion Canvas and Revideo use imperative generator timelines, a good mental model, but have fewer docs and examples and an uncertain upstream. Manim/ManimGX stays the Python option and is already integrated here.

### Cited Findings
- Remotion publishes official agent skills and a Claude Code plugin that encode API conventions to prevent buggy code. — [Remotion AI skills](https://www.remotion.dev/docs/ai/skills)
- PixiJS also publishes agent skills (e.g. pixijs-filters, custom rendering). — [skills.sh pixijs-filters](https://skills.sh/pixijs/pixijs-skills/pixijs-filters)

### Inferences
- Suggested stack to try: Remotion as the timeline, audio and caption harness; PixiJS (with pixi-filters) or Three.js orthographic canvases for effects and crowds; Lottie/Rive for rigged illustrated characters.

### Gaps
- No head-to-head study of agent success rates across these tools exists that I could find.
