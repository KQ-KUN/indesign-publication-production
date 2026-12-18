# Compatibility ledger · 1.0.0-rc.1

## InDesign

| Version | Windows | macOS Intel / Apple silicon | Action |
|---|---|---|---|
| 2020 / 15.x | API candidate | bridge only simulated | probe on compatible desktop |
| 2021 / 16.x | API candidate | bridge only simulated | probe |
| 2022 / 17.x | API candidate | bridge only simulated | retain MasterSpread identifiers |
| 2023 / 18.x | API candidate | bridge only simulated | run JSX |
| 2024 / 19.x | API candidate | bridge only simulated | probe and proof |
| 2025 / 20.x | API candidate | bridge only simulated | probe and proof |
| 2026 / 21.x | 21.5.1.73 COM, JSX, links, styles, INDD and PDF observed | bridge only simulated | preferred tested build on Windows |
| Later | discovery by registration | discovery by bundle | repeat full proof |

21.5.1.73 is the earliest build exercised here. There is no verified lower bound for other installations. A candidate means relevant DOM members predate the release. OS compatibility, licensing and automation permissions must still be checked locally. Before 15.x is outside the target. If a probe fails, use planning and a Scripts panel handoff or move a copy to the tested build. Never overwrite a legacy INDD during conversion.

## API inventory

Each class link points to the archived CS6 (8.0) JavaScript reference, the historical baseline used here, not a claim about first introduction. Major members have historical documentation. Exact enum spelling, preference combinations and bridge behavior are confirmed only where exercised. No required rename was identified for these calls.

| ExtendScript object | Members and purpose |
|---|---|
| [Application](https://documentation.help/InDesign-CS6/pc_Application.html) | doScript, modalState, fullName, pdfExportPreferences, documents, fonts, scriptPreferences |
| [Document](https://documentation.help/InDesign-CS6/pc_Document.html) | save, exportFile, recompose, masterSpreads, paragraphStyles, documentPreferences, viewPreferences, fonts, pages, metadataPreferences |
| [Page](https://documentation.help/InDesign-CS6/pc_Page.html) | bounds, textFrames, rectangles, ovals, id |
| [Spread](https://documentation.help/InDesign-CS6/pc_Spread.html) | pages (reference workflow) |
| [MasterSpread](https://documentation.help/InDesign-CS6/pc_MasterSpread.html) | pages (Parent in current UI, keep masterSpreads in JSX) |
| [TextFrame](https://documentation.help/InDesign-CS6/pc_TextFrame.html) | parentStory, parentPage, overflows, contents, geometricBounds |
| [Story](https://documentation.help/InDesign-CS6/pc_Story.html) | appliedFont, pointSize, leading, contents, paragraphs (story-wide overflow review also recommended) |
| [ParagraphStyle](https://documentation.help/InDesign-CS6/pc_ParagraphStyle.html) | leading, justification, hyphenation, appliedFont, fillColor |
| [CharacterStyle](https://documentation.help/InDesign-CS6/pc_CharacterStyle.html) | character formatting (mapping guidance) |
| [ObjectStyle](https://documentation.help/InDesign-CS6/pc_ObjectStyle.html) | frame formatting (guidance) |
| [Rectangle](https://documentation.help/InDesign-CS6/pc_Rectangle.html) | place, fit, graphics, geometricBounds, insertLabel, extractLabel |
| [Image](https://documentation.help/InDesign-CS6/pc_Image.html) | effectivePpi, rotationAngle, shearAngle, itemLink, geometricBounds |
| [Link](https://documentation.help/InDesign-CS6/pc_Link.html) | filePath, status / LinkStatus.NORMAL |
| [Font](https://documentation.help/InDesign-CS6/pc_Font.html) | status / FontStatus.INSTALLED |
| [PDFExportPreference](https://documentation.help/InDesign-CS6/pc_PDFExportPreference.html) | pageRange, exportReaderSpreads, viewPDF, useDocumentBleedWithPDF, cropMarks, bleedMarks, registrationMarks, colorBars, pageInformationMarks |

Use the [JavaScript DOM](https://www.indesignjs.de/extendscriptAPI/indesign-latest/Document.html) alongside Adobe's [Parent page terminology](https://helpx.adobe.com/indesign/desktop/create-and-organize-pages/create-and-manage-parent-pages/about-parent-pages.html). [UXP idjs](https://developer.adobe.com/indesign/uxp/introduction/next-steps/script-and-plugin/) has its own version history. The local runner uses BOM JSX, literal includes, ExtendScript File/Folder, native arrays and collection everyItem/getElements. Input JSON is emitted as a literal. The public sample creates paragraph styles and vector shapes. The raster fixture tests place/fit, actual graphic bounds and PPI. DOCX import through Word paragraph style maps, character/object styles, threaded stories and Parent page composition are production instructions, outside these native fixtures.

## Desktop recovery and installation

Use the commands in README from the extracted Skill root. Launch only after choosing a registered target. Pass --target with the exact ProgID or absolute .app path when needed. Windows resolves LocalServer32 paths including spaces and Unicode. Run Python from PowerShell 7 or 5.1. The bridge needs Windows PowerShell 5.1 for COM, uses DoScript with JavaScript language ID 1246973031 and does not override execution policy. If blocked use an approved signed runner or the [Scripts panel](https://helpx.adobe.com/indesign/desktop/automation-and-scripting/document-automation/automate-workflows-with-scripts.html). Keep one host ready, resolve dialogs and compare the reported executable before accepting results.

On macOS keep the app in /Applications or ~/Applications, choose the bundle path and allow the calling application to control InDesign in Privacy & Security → Automation. The launcher reads Info.plist and process paths then uses osascript and do script language javascript. On each architecture run doctor, runtime_probe, tide and the linked fixture. Check output location, three and five pages respectively, links and overset. For other roots use the Scripts panel until discovery is configured. Linux, WSL and cloud sessions without desktop access support planning and inspection only.

For each extra build input use --input followed by a file path. Literal quoted includes and demo inputs are fingerprinted automatically. Dynamic external resources need explicit inputs. After a timeout call python scripts/indesign_runtime.py status JOB --wait-seconds 10. Inspect worker.log, host.stderr.txt, status.json and the app if interrupted. A crashed worker may leave a running host. Match the job ID in the temporary indesign-publication-production/host.lock.json (or INDESIGN_SKILL_STATE_DIR), reconcile saved outputs and archive only that stale lock when the host is idle and the worker is gone. Check the demo run.lock too. Never replay an uncertain export.

## Protecting approvals

For ordinary folders store the approval snapshot outside the protected tree and retain a trusted copy. For Git pin the approved commit because HEAD alone checks only pending changes. Include approved links in scope.

~~~sh
python scripts/check_frozen_scope.py PROJECT --scope cover.pdf --scope photos --snapshot APPROVAL.json
python scripts/check_frozen_scope.py PROJECT --check APPROVAL.json
python scripts/check_frozen_scope.py PROJECT --base APPROVED_COMMIT
~~~

PDF trim dimensions and --edges-mm LEFT BOTTOM RIGHT TOP are in unrotated physical millimetres. Rotation is checked independently. The inspector applies UserUnit, uses CropBox defaults and reports boxes present before fallback. It checks a tight artwork contract with Media, Crop and Bleed equal to the requested outer size. Printer marks or a larger media sheet require a different contract.

## Client matrix

| Client and evidence | Discovery and use | Execution boundary |
|---|---|---|
| [Codex](https://developers.openai.com/codex/skills/) · current session | project .agents/skills or user ~/.agents/skills, invoke by name | shell tested with desktop permission, fresh ZIP rediscovery pending |
| [Claude Code](https://code.claude.com/docs/en/skills) · 2.1.153 Windows project discovery, manual load, doctor and COM probe observed with a loopback model stub | .claude/skills or ~/.claude/skills, descriptive match or /indesign-publication-production | allow file reads and Python execution, then check desktop access |
| [DSH](https://github.com/deepseek-ai/deepseek-harness/blob/master/docs/subsystems/skills.md) · documented | .dsh/skills, .agents/skills or skills under configured DSH/agents home | filesystem provider plus Skill tool, file and [shell](https://github.com/deepseek-ai/deepseek-harness/blob/master/packages/shell/shell/README.md) tools required |
| [Kimi Code](https://moonshotai.github.io/kimi-code/en/customization/skills) · documented | .agents/skills | inspect command permissions |
| Kimi Work · pending | check local import UI and resource visibility | manual handoff if shell unavailable |
| [Cursor](https://cursor.com/docs/skills) · pending local check | try .cursor/skills | require local terminal |
| [Gemini CLI](https://geminicli.com/docs/cli/using-agent-skills/) · documented | use skills install and list | sandbox must see local files |
| [Agensi](https://www.agensi.io/docs/packaging) · isolated simulation | MCP supplies text and temporary standalone scripts | layout plan, raster inspection, DOCX checks, PDF geometry, handoff |

For Claude and DSH ask the client to load the named skill, read references/image-geometry.md and report the actual root. The shell may start in the manuscript workspace. Quote the absolute Python script and input paths. Check doctor there before granting desktop work. A remote shell cannot bind local COM or Apple Events. If scripts are blocked, create the handoff once and run it from the Scripts panel. The [Agent Skills format](https://agentskills.io/specification) keeps client metadata optional. [Agensi delivery](https://www.agensi.io/docs/how-agents-load-skills) excludes persistent helpers, native jobs and binary examples. Do not save MCP scripts into the project.
