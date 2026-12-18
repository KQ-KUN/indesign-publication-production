# InDesign Publication Production

Turn manuscripts and artwork into editable Adobe InDesign publications with repeatable placement, source protection and page checks.

![Low Tide, three fictional pages](preview.png)

[Open the three-page sample](Low-Tide.pdf)

[简体中文](README.zh-CN.md) · [Compatibility and recovery](references/compatibility.md) · [Changes](CHANGELOG.md)

Choose an editorial grid, map Word paragraph styles, calculate five image arrangements, keep captions attached and inspect actual frame geometry. Protect an approved cover while correcting a single paragraph or assembling an issue.

## First run

1. Extract the local ZIP into a folder named indesign-publication-production under .agents/skills in the project or .claude/skills for Claude Code. SKILL.md sits directly inside that folder. Restart the client. Use a writable project copy for the demos.
2. Open your intended InDesign version. From the Skill folder run the commands below with Python 3.10+ in a fresh virtual environment. Use python3 on macOS.
3. Give the agent a copy of the manuscript or INDD with linked assets. Specify trim, locked pages and intended output. Review the resulting INDD and exported PDF together.

~~~sh
python -m pip install -r requirements.txt
python scripts/indesign_runtime.py doctor
python scripts/indesign_runtime.py run scripts/runtime_probe.jsx --expect-prefix PASS
python scripts/indesign_runtime.py run scripts/tide.jsx --expect-prefix PASS
~~~

The last command creates a new Low Tide folder under .artifacts. A pending receipt gives the job path. Use status with that path until terminal. The issue uses native vector illustrations. For linked raster tests run these in sequence from the Skill directory. Wait for COMPLETED before verification.

~~~sh
python scripts/image_layout_examples.py prepare
python scripts/indesign_runtime.py run scripts/image_layout_demo.jsx --expect-prefix PASS --wait-seconds 60
python scripts/image_layout_examples.py verify
~~~

For a Word style map and text comparison see [manuscript checks](references/production-pitfalls.md#comparing-a-word-manuscript).

## Try these briefs

- Claude Code — /indesign-publication-production Make a 185 × 260 mm journal with 16 mm margins, two columns and a 7 mm gutter. Map Heading 1 and Body. Flag unmapped styles.
- Codex — Use $indesign-publication-production to correct the page 4 date, keep the approved cover and inspect affected pages.
- DeepSeek Harness — Load indesign-publication-production. Check two photographs in a 73 mm column, preserve Left/Right captions and report missing native evidence.

## Desktop and agent support

Recommended baseline is Windows with InDesign 2026 **21.5.1.73**. Probe other builds first. The macOS bridge needs Apple Events permission. Linux and remote agents can prepare work. Codex, Claude Code and DSH need local file and shell access for the desktop path. Agensi has a separate text and standalone-tool package. See the [client guide](references/platforms-and-clients.md) and [evaluation protocol](evaluations/README.md).

Independent free [MIT](LICENSE) project. Supply your own licensed InDesign installation. Report a reproducible case with sanitized versions and steps in [Issues](https://github.com/KQ-KUN/indesign-publication-production/issues).
