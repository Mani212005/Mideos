# Mideos – Programmable AI Video Generation Engine

Generate 9:16 vertical short-form educational videos from a script using:

- **Human** topic and script
- **Deepgram** TTS for voice
- **Gemini** to generate Manim animation code
- **Manim** + **MoviePy/FFmpeg** for rendering and assembly

## Setup

- Python 3.9+
- FFmpeg installed
- Manim Community: `pip install manim`
- API keys: `GEMINI_API_KEY`, `DEEPGRAM_API_KEY` (e.g. in `.env`)

```bash
pip install -e .
# Or: pip install -r requirements.txt && pip install -e .
```

## Usage

**CLI**

```bash
mideos examples/backprop_script.txt -t "What is Backpropagation?" -o ./output
# Or from stdin:
cat examples/simple_script.txt | mideos -
```

**Python**

```python
from mideos import VideoGenerator

gen = VideoGenerator(aspect_ratio="9:16", resolution=(1080, 1920))
video_path = gen.create(
    script="Your narration script here.",
    title="Your Video Title",
    duration=30,
)
print(video_path)  # path to final.mp4
```

## API & dashboard

```bash
uvicorn mideos.api.main:app --reload
# Open http://127.0.0.1:8000 for the dashboard; use /api/v1/videos to create jobs.
```

Optional: set `DATABASE_URL` (e.g. `postgresql://...` or `sqlite:///./mideos.db`) to persist jobs.

## Repository layout

- `src/mideos/core/` – script parser, TTS, visual generator, video assembler, video generator
- `src/mideos/models/` – Gemini and Deepgram clients
- `src/mideos/rendering/` – Manim executor, code validator, vertical config
- `src/mideos/utils/` – config, logger
- `templates/short_form/` – style templates
- `examples/` – sample scripts
- `tests/` – tests

## License

MIT. Animation: Manim Community. TTS: Deepgram. LLM: Google Gemini.
