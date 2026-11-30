# Running the upstream pipeline on GitHub Actions

## What is preserved

The project keeps the upstream workflow design rather than replacing it with a new scene generator:

1. Scene construction in Python/Blender, with timed camera moves, geometry, materials, animation, labels, and lighting.
2. Word-timed scene cues and script alignment.
3. Caption rendering in the original `cards` or `phrases` styles.
4. Clean-master and captioned-video encoding through FFmpeg.
5. Frame scanning, suspect-frame inspection, final QA sheets, and reference-video teardown.
6. Claude Skills, API notes, kit guide, reference analyses, and production records.
7. Three original example scenes and their scripts/timing data.

See `kit/README.md`, `kit/GUIDE.md`, `kit/API.md`, and `docs/pipeline-runbook.md` before making scene changes.

## GitHub workflows

### 1. Engine smoke test

Open **Actions → Upstream engine smoke test → Run workflow**.

This runs the upstream kit's small end-to-end self-test on a standard Ubuntu runner. It checks Blender Python, the scene template, frame rendering, FFmpeg encoding, captions, and QA output.

### 2. Full upstream example

Open **Actions → Render upstream example → Run workflow**.

The default example is the upstream English septic-system explainer. The workflow:
- installs Blender's Python module `bpy` and FFmpeg;
- uses the original scene file and its original English subtitle timing data;
- renders on CPU, not on an assumed GPU;
- generates a silent track, so no ElevenLabs/Higgsfield voice generation is required;
- produces the captioned MP4 and clean master as workflow artifacts.

The default render is 540x960 at 8 Cycles samples and is upscaled for final 1080x1920 caption encoding. Increase resolution or samples only after the first CPU run completes. A full 66-second scene can be expensive on a four-core runner.

## Local setup

Install a Python version supported by the selected `bpy` wheel, then install the pinned packages listed in the workflow. Install FFmpeg separately. Run `bash kit/selftest.sh` to validate the engine before editing a full example.

## Secrets and local job files

- `job.env` is local per-job configuration and is ignored by Git; the committed `job.env.example` is the template.
- Never commit `urls.sh`, API keys, presigned URLs, raw voice recordings, or private credentials.
- The default GitHub workflows request only `contents: read` and upload their results as Actions artifacts.

## Upstream-specific notes

The original remote GPU-box workflow and paid voice-generation path remain documented in the Skills, but are not part of the free CPU workflow. They should be treated as optional integrations, not as prerequisites for the local engine smoke test.
