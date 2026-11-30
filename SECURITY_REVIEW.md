# Security review and adaptation notes

## Scope

This repository is a source-preserving adaptation of the public upstream project:
- Upstream: https://github.com/booiyk/3d-engineering-video-claude-skills
- Upstream revision inspected: `8978568bee82b51a956087b24992b36214931e2e`
- Adaptation goal: retain the original scene engine, production kit, skills, examples, timing/caption pipeline, reference teardown tools, and production documentation while disabling unsafe or unavailable external side effects.

This is a static review and a set of defensive changes. It is **not** a formal security audit, malware certification, or proof that arbitrary scene scripts are safe.

## Changes made

| Upstream behavior | Adaptation |
|---|---|
| `kit/box/setup.sh` downloads and executes the uv installer with `curl | sh`, then downloads a font | Replaced by a local dependency preflight. It performs no remote installation. |
| `kit/box/after.sh` waits for presigned upload URLs and sends render files to external storage | Disabled. GitHub Actions artifacts are the intended output channel. |
| `kit/box/up.sh` sends arbitrary local files to a supplied URL | Disabled. |
| `kit/newjob.sh` downloads a font from a moving upstream URL | No automatic font download. Supply a trusted local font explicitly. |
| `kit/selftest.sh` deletes a caller-supplied path with `rm -rf` | Restricted to `/tmp/kit_selftest_safe` and descendants. |
| Multi-process scene render used persistent Cycles data in the first example | Disabled persistent data in the sample scene to avoid stale animated geometry across render processes. |
| Caption and scan tools assumed 1080x1920 source frames | Added safe upscaling for lower-resolution CPU test renders before encoding and scan analysis. |

## Important remaining execution boundary

The original architecture is deliberately code-driven. Scene scripts are Python programs and the kit loads trusted local helper code (including the upstream `exec(open(...).read())` pattern). Python and Blender scene files can execute arbitrary code with the permissions of the process running them.

Therefore:
- Only run scene files and Skills from this repository revision after reviewing changes.
- Do not point the tools at scene scripts from unknown repositories, downloaded archives, or user-supplied untrusted files.
- Do not run the pipeline with administrator privileges.
- Do not put credentials in `job.env`, source files, prompt files, or committed Markdown.
- Treat generated `.blend` files as executable content when opened with scripts enabled.

## External services and costs

The upstream Higgsfield render integration, presigned upload path, and external voice-generation steps are not enabled in the default GitHub workflows. The original Skills and documentation are retained for reference and are explicitly optional. A standard public GitHub-hosted runner is CPU-only; this adaptation does not pretend that it supplies an L40S GPU.

The example render workflow uses the upstream septic-system scene and its existing English word timings, produces English captions, and creates a silent audio bed rather than calling a paid TTS provider. It renders at a configurable resolution and sample count.

## Binary distribution files

The upstream `dist/*.zip` bundles and preview contact-sheet images are not imported in this source-only security pass because the available GitHub connector cannot inspect their binary contents reliably. They are not required to run the source pipeline. The upstream source files, skills, examples, and Markdown production records are retained. The binary archives should only be added after independent extraction and inspection.

## Validation status

- Static source review: performed for the installer, upload, self-test, scene-kit, caption, render, and reference-analysis paths described above.
- Automated smoke test: provided as `.github/workflows/test-engine.yml`; it must be run in GitHub Actions to establish runtime compatibility.
- Full example render: provided as `.github/workflows/render-upstream-example.yml`; it must be run separately and may take a long time on CPU.
- No successful CI run or MP4 is claimed until GitHub Actions reports success and publishes the artifact.

## Reporting a concern

If a script unexpectedly accesses the network, writes outside its job directory, requests credentials, or starts unrelated processes, stop the run and review the exact command and log before continuing.
