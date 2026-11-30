# 3D Engineering Video Engine

A clean, CPU-first Blender pipeline for producing short engineering explainer videos on GitHub Actions.

## Current status

- Repository scaffold and automated render workflow.
- First workflow run renders a 10-second technical motion-graphics test.
- No narration or external AI services are required.
- English-only source code, configuration, and on-screen subtitles.
- The first test validates the rendering pipeline; the final subject and storyboard are selected separately.

## Run locally

Install Blender 4.x and FFmpeg, then run:

```bash
blender --background --python blender/main.py -- --config config/video.json
```

The output is written to `output/engineering-test.mp4`.

## Run on GitHub

Open **Actions → Render video → Run workflow**. The MP4 is uploaded as a workflow artifact.

The workflow uses a standard GitHub-hosted Ubuntu runner and CPU rendering. Public-repository standard runner usage is free, but compute, disk, concurrency, and job-duration limits still apply.

## Safety and reproducibility

- No third-party API keys or upload services.
- No shell installer downloaded and executed at runtime.
- GitHub Actions are pinned to full commit SHAs.
- Workflow token permissions are read-only.
- Generated files stay in the repository's `output/` directory.
