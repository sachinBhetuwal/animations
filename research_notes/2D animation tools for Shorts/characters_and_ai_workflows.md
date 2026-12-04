# 2D character runtimes, assets, and AI-agent animation workflows (2025-2026)

## Which 2D character runtimes (Rive, Spine, Lottie, DragonBones, sprite sheets) fit a headless code-driven pipeline?

### Takeaway
Lottie and Rive are the practical choices because both can be rendered frame by frame inside Remotion (or Revideo), and Lottie can also be rasterised without a browser by native tools. Spine runtimes need a paid editor licence. DragonBones looks abandoned.

### Cited Findings
- Rive's React runtime cannot render to a bitmap itself. For offline or server-side rendering, Rive's docs send you to Revideo and Remotion, which both support Rive — [Rive docs: rendering to a bitmap](https://rive.app/docs/runtimes/react/rendering-to-a-bitmap)
- Rive's video export from the editor (H.264, GIF, PNG/SVG sequence, WebM) runs on Rive's Cloud Renderer and needs a paid plan. It is not a local headless path — [Rive docs: exporting for video](https://rive.app/docs/editor/exporting/exporting-for-video-and-static-design)
- Rive's Android runtime can render bitmaps, for example for snapshot testing or video built from data-bound files — [Rive Android: rendering to a bitmap](https://rive.app/docs/runtimes/android/rendering-to-a-bitmap)
- Revideo renders headless to a file with `renderVideo()` anywhere Node and a headless browser run — [Revideo README](https://raw.githubusercontent.com/midrender/revideo/main/README.md)
- Remotion has `@remotion/rive` (`<RemotionRiveCanvas>`) and `@remotion/lottie` — [Remotion Rive](https://www.remotion.dev/docs/rive/); [Remotion Lottie](https://www.remotion.dev/docs/lottie)
- `@remotion/lottie` is built on lottie-web and seeks with `goToAndStop()`. Some expressions do not render deterministically and can flicker. It cannot use other renderers such as SVG, and `setSubFrame()` is unsupported — [Remotion Lottie docs](https://www.remotion.dev/docs/lottie)
- Native, browser-free Lottie rasterisers:
  - rlottie-python, a ctypes wrapper, renders and saves frames through Pillow — [PyPI rlottie-python](https://pypi.org/project/rlottie-python/1.3.4)
  - python-lottie's `lottie_convert.py` handles dotLottie and outputs PNG, GIF and WebP (needs cairosvg and Pillow) — [PyPI lottie](https://pypi.org/project/lottie/0.6.6)
  - rasterlottie is a pure-Rust headless CLI that renders PNG, GIF and MP4 from `.lottie` files — [docs.rs rasterlottie](https://docs.rs/crate/rasterlottie/0.2.0)
  - puppeteer-lottie-cli renders through headless Chrome to images, GIF or MP4 — [unpkg puppeteer-lottie-cli](https://unpkg.com/puppeteer-lottie-cli@1.0.9/readme.md)
- Spine runtimes are free to integrate, but if you ship any Spine runtime code you need a valid Spine Editor licence. That includes pixi-spine, which uses spine-ts — [Spine Runtimes License](https://eu.esotericsoftware.com/spine-runtimes-license); [Esoteric licensing blog](https://us.esotericsoftware.com/blog/Our-new-licensing-explained)
- Exports that play back without the runtime (sprite sheets, video, GIF) do not need a Spine licence — [Esoteric forum](https://en.esotericsoftware.com/forum/d/17246-license-for-runtimes)
- One forum post says Spine Essential is enough under $500k annual revenue. Tiers are Essential, Professional and Enterprise — [Esoteric forum](https://ar.esotericsoftware.com/forum/d/28670-discussion-on-using-the-spine-runtime-for-commercial-purposes); prices at [Spine purchase](https://esotericsoftware.com/spine-purchase)
- A user-maintained listing marks DragonBones as discontinued, with the developer unresponsive for years and downloads broken. No official dated notice was found — [AlternativeTo](https://alternativeto.net/software/dragonbones/about)
- A successor called "LoongBones" is discussed on the Defold forum — [Defold forum](https://forum.defold.com/t/hope-defold-can-continue-to-support-the-new-loongbones/81757)

### Inferences
- For this workspace (Python and ManimGX), the cheapest route is to rasterise Lottie or sprite frames in Python, with rlottie-python or python-lottie, and feed them in as `ImageMobject` textures per tick. That avoids adding a browser renderer.
- Rive state machines (walk, carry, sit blends) only really pay off through Remotion or Revideo, which run a headless Chrome.
- For 80 characters in a crowd, render each cycle once to a sprite sheet, then instance it with phase offsets. That is far cheaper than 80 live Lottie or Rive instances.
- Spine is only worth paying for if you also want its editor. Its exported sprite sheets need no licence.

### Gaps
- Current Spine prices were not retrieved.
- No measured comparison of Rive rendering fidelity in Remotion versus Revideo.
- How well rlottie handles expressions and mattes compared with lottie-web was not checked.

## Where can I get good free or cheap 2D character assets and rigs, and under what licences?

### Takeaway
Open Peeps (CC0) and Kenney or OpenGameArt sprites (CC0) are the safest free sources. LottieFiles free animations and Rive community files are usable commercially, but with conditions: the Lottie Simple License, and CC BY 4.0 (attribution required) for Rive. Humaaans' licence is unclear.

### Cited Findings
- **LottieFiles free animations:** covered by the Lottie Simple License. Free download and commercial use are allowed. You may not compile LottieFiles content into a competing service or add DRM — [LottieFiles help](https://help.lottiefiles.com/animation-licensing-basics-)
- **LottieFiles conflict:** LottieFiles' After Effects plugin docs say licences vary by creator (CC, royalty-free, custom), so check each animation's page — [LottieFiles docs](https://docs.lottiefiles.com/en/integrations/after-effects/02_explore/premium-animations)
- **Rive community files:** shared under CC BY 4.0, so attribution is required. Any file can be remixed into a copy you can edit — [Rive community overview](https://rive.app/docs/community/community-overview)
- **Open Peeps:** CC0, free for commercial use, no attribution needed. It is a modular kit of mix-and-match vector parts — [openpeeps.com](https://openpeeps.com)
- **Humaaans:** sources conflict on the licence.
  - One source calls it free for commercial use but not CC0, and forbids redistributing it as a competing library — [licenseorg Humaaans](https://licenseorg.com/guide/design-graphics/humaaans)
  - A university guide lists it as CC BY-NC 4.0 — [eCampusOntario](https://ecampusontario.pressbooks.pub/inclusivemedia/?p=104)
- **Kenney platformer characters:** CC0. The "extra animations" pack has only a 2-frame walk; the full walk cycle is in the default platformer pack — [OpenGameArt](https://opengameart.org/node/20939)
- **Other CC0 walk sprites:** Character Prototype Animated — [OpenGameArt](https://opengameart.org/content/character-prototype-animated)

### Inferences
- Open Peeps' separate body, face and pose parts suit a cut-out puppet rig in code: rotate limb groups about their joints. Re-colour and re-mix them for a crowd of 80.
- Most game sprites (Kenney, OpenGameArt) are pixel or platformer styled and may clash with a polished explainer look.

### Gaps
- No itch.io character-pack licences were checked.
- No free source was found with ready-made "carry bag" or "sit" cycles in a clean flat explainer style. Expect to rig these yourself or buy them.

## How can characters be animated procedurally in code (IK, cut-out puppet rigs)?

### Takeaway
No dedicated source was retrieved for this question. What follows is a general recommendation.

### Cited Findings
- Motion Canvas is procedural TypeScript on a single canvas and aimed at informative vector animation — [Remotion compare page](https://www.remotion.dev/docs/compare/motion-canvas); [buildwithmatija](https://www.buildwithmatija.com/blog/md/remotion-vs-motion-canvas-code-driven-video)

### Inferences
- A cut-out rig is a hierarchy of SVG or PNG parts with pivot points. Add two-bone analytic IK for legs and arms, plus a sinusoidal walk cycle with hip bob. Any engine can do this, ManimGX included. Carrying a bag is the hand IK target pinned to the bag.

### Gaps
- I found no sources on IK libraries for PixiJS or Motion Canvas, and none on puppet-rig examples. This needs a follow-up search.

## Which AI-agent or LLM-driven video pipelines produce good results, and how do they fail?

### Takeaway
Remotion has the most productised agent support: official Agent Skills, a Claude Code plugin and an AI SaaS template. Manim + LLM research shows the code usually runs, but layout, overlap and timing fail unless the agent sees the rendered frames.

### Cited Findings
- Remotion publishes official Agent Skills for Claude Code, Codex, Cursor and others: `npx skills add remotion-dev/skills` — [Remotion AI skills](https://www.remotion.dev/docs/ai/skills)
- Remotion also ships a prompt-to-motion-graphics SaaS starter template — [Remotion AI SaaS template](https://www.remotion.dev/docs/ai/ai-saas-template)
- A guide claims that with the skills Claude writes "production-quality" components on the first try. This is an unmeasured, vendor-adjacent claim — [Tella blog](https://www.tella.com/blog/how-to-use-remotion-agent-skills-with-claude-code)
- Motion Canvas has no equivalent official agent skill or prompt workflow. You would supply your own conventions and render-check loop — [AutoAE (promotional)](https://autoae.online/blog/motion-canvas-vs-remotion)
- Remotion needs a company licence; Motion Canvas is fully open source — [Remotion compare](https://www.remotion.dev/docs/compare/motion-canvas)
- **TheoremExplainAgent (ACL 2025):** a planner agent plus a coding agent produce Manim videos up to 10 minutes long. Its main failures are Manim code hallucinations and LaTeX errors — [arXiv 2502.19400](https://arxiv.org/abs/2502.19400)
- **ManiBench (2026):** two failure modes. "Syntactic hallucinations" are valid Python that is invalid against the Manim CE API. "Visual-logic drift" covers events out of order or mistimed — [arXiv 2603.13251](https://arxiv.org/pdf/2603.13251)
- **"See Before You Code" (2026):** code that runs does not mean a good render. The main bottleneck is spatial layout (viewport overflow, overlap), and render feedback is the proposed fix — [HF papers 2605.15585](https://huggingface.co/papers/2605.15585.md)
- **PhysicsSolutionAgent (2026):** RAG over the Manim docs, a multi-attempt error-fix loop, and a VLM that reviews screenshots — [arXiv 2601.13453](https://arxiv.org/pdf/2601.13453)
- **Other tools:** newer HTML/code-to-video tools such as HeyGen HyperFrames position themselves against Remotion — [HyperFrames vs Remotion](https://hyperframes.heygen.com/guides/hyperframes-vs-remotion)

### Inferences
- The quality lever is the loop (render, look at the frames, fix) more than the framework. This workspace already does that with `inspect` storyboards and the video-review skill, which matches the research.
- ManimGX is niche, so expect API hallucinations from training data on Manim CE or ManimGL. Keeping `llms.txt` and the skill docs in context, as the workspace does, is the right mitigation.

### Gaps
- No independent benchmark compares the visual quality of agent output across Remotion, Motion Canvas and Manim.
- No showcase of agent-made character animation (as opposed to motion graphics) was found.

## Which tool's API is most familiar to LLMs: Remotion (React), Motion Canvas (generators) or Blender bpy?

### Takeaway
I found no direct measurement. Indirect signals favour Remotion and React, then Manim CE and bpy, with Motion Canvas the least represented.

### Cited Findings
- Remotion is the only one of these with official LLM skills and AI templates, which suggests a large ecosystem — [Remotion AI skills](https://www.remotion.dev/docs/ai/skills)
- Even widely used Manim CE suffers frequent API hallucinations in LLM output — [ManiBench](https://arxiv.org/pdf/2603.13251)

### Inferences
- React and JSX are heavily represented in LLM training data, so a declarative Remotion composition is the easiest for an agent to write correctly. Motion Canvas's generator and yield style, and its smaller user base, mean more errors. bpy is common, but its API changes between versions and causes drift.

### Gaps
- I found no quantitative study of training-data prevalence or of per-framework code-generation accuracy.
