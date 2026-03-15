# Mideos – Programmable AI Video Generation Engine

## 1. Overview

Mideos is a modular system that generates educational or explanatory videos using structured inputs and code-driven visual rendering.

Unlike traditional AI video generators, this system does not rely on generative video diffusion models. Instead, it uses:

- Human-defined topic and script
- AI-generated voice (TTS)
- LLM-generated animation code (e.g., Manim)
- Programmatic video assembly
- Human validation loop

The system focuses on **precision, reproducibility, and educational content quality**.

### Target Format
- **Aspect Ratio:** 9:16 (vertical/portrait)
- **Resolution:** 1080x1920 pixels
- **Format:** Short-form video content (optimized for TikTok, YouTube Shorts, Instagram Reels)

---

## 2. Core Philosophy

- **Human controls idea and narrative**
- **AI assists with automation and speed**
- **Visuals are generated via code** (deterministic)
- **Human remains final quality gate**

---

## 3. System Architecture

### High-Level Pipeline

```
Human Input (Topic + Script)
        ↓
Voice Generation (Deepgram TTS)
        ↓
Visual Code Generation (Gemini-3-preview → Manim code)
        ↓
Video Rendering (Manim Engine)
        ↓
Audio + Video Synchronization
        ↓
Final Video Output
        ↓
Human Review & Feedback Loop
```

---

## 4. Functional Modules

### Module 1: Topic Input (Manual)

**Input:**
- Topic Title
- Brief Description
- Target Audience
- Video Duration (optional, recommended: 15-60 seconds for short-form)

**Output:**
- Structured metadata JSON

**Example:**
```json
{
  "title": "What is Backpropagation?",
  "description": "Explain backpropagation in simple terms",
  "audience": "Beginner ML students",
  "duration": "60 seconds",
  "aspect_ratio": "9:16",
  "resolution": {
    "width": 1080,
    "height": 1920
  }
}
```

---

### Module 2: Script Input (Manual)

**Input:**
- Full narration script provided by human

**Optional Enhancements:**
- Script segmentation into scenes
- Automatic timestamp suggestion
- Sentence-to-visual mapping

**Output:**
- Structured script object

**Example:**
```json
{
  "scenes": [
    {
      "scene_id": 1,
      "text": "Backpropagation is a way neural networks learn...",
      "estimated_duration": 12
    }
  ]
}
```

---

### Module 3: Voice Generation (TTS)

**Service:**
- Deepgram TTS API (initial version)
- Future extensibility to ElevenLabs, Azure, etc.

**Process:**
1. Send script text to TTS engine
2. Generate high-quality narration
3. Return `.wav` or `.mp3`

**Output:**
- `voice_track.wav`
- Word-level timestamps (if supported)

---

### Module 4: Visual Generation (Code-Based Rendering)

This module generates animation code instead of raw video.

**Model Used:**
- Gemini-3-preview (for code generation)

**Process:**

For each scene:
1. Send scene text to LLM
2. LLM generates Manim animation code
3. Validate generated code
4. Render scene video via Manim

**Visual Engine: Manim**

- **Framework:** Manim Community
- **Language:** Python
- **Rendering Engine:** FFmpeg
- **Aspect Ratio:** 9:16 (portrait mode)
- **Resolution:** 1080x1920 pixels
- **Frame Rate:** 60 fps (recommended for smooth animations)

**Example Generated Code:**
```python
from manim import *

class BackpropScene(Scene):
    def construct(self):
        # Configure for 9:16 aspect ratio
        config.pixel_width = 1080
        config.pixel_height = 1920
        config.frame_width = 9
        config.frame_height = 16
        
        title = Text("Backpropagation").scale(1.2)
        self.play(Write(title))
        self.wait(2)
```

**Output:**
- Scene video files (`scene_1.mp4`, `scene_2.mp4`)

**Optional: Raw Footage Integration (Future)**

Instead of code-only visuals, system may:
- Fetch stock footage from APIs
- Use licensed content libraries
- Mix real-world clips with animations

---

### Module 5: Editing & Assembly

**Process:**
1. Concatenate scene videos
2. Align with voice track
3. Add:
   - Background music (optional)
   - Subtitles (auto-generated)
   - Transitions
4. Export final `.mp4`

**Tools:**
- FFmpeg
- MoviePy (Python)
- Custom editor module

---

## 5. Human-in-the-Loop System

After rendering, the user can:

- ✅ Approve
- 🔄 Regenerate specific scene
- ✏️ Modify script
- 🎨 Change animation style
- ⏱️ Adjust pacing

This ensures **quality control**.

---

## 6. Non-Functional Requirements

| Category | Requirement |
|----------|-------------|
| **Determinism** | Same script → reproducible video |
| **Modularity** | Each module independently replaceable |
| **Extensibility** | Plug-and-play TTS / LLM models |
| **Cost Efficiency** | Avoid expensive video diffusion models |
| **Scalability** | Batch video generation support |
| **Video Format** | 9:16 aspect ratio, 1080x1920 pixels, MP4 codec |
| **Content Length** | Optimized for 15-60 second short-form videos |

---

## 7. Future Enhancements

- Automatic script generation
- Style presets (minimal, cinematic, academic)
- Auto scene detection from script
- Subtitle auto-generation (optimized for vertical viewing)
- Web UI dashboard
- Cloud rendering (AWS GPU instances)
- Direct platform upload (TikTok, YouTube Shorts, Instagram Reels API integration)
- Trending hashtag suggestions
- Engagement hooks optimization (first 3 seconds)

---

## 8. Suggested Tech Stack

| Layer | Technology |
|-------|------------|
| **Backend** | Python (FastAPI) |
| **LLM** | Gemini-3-preview |
| **TTS** | Deepgram |
| **Animation** | Manim |
| **Rendering** | FFmpeg |
| **Editing** | MoviePy |
| **Storage** | Postgress |
| **Deployment** | Docker + Railway |

---

## 9. Data Flow Example

```
User Inputs Script
      ↓
Deepgram generates voice.wav
      ↓
Gemini generates manim_scene_1.py
      ↓
Manim renders scene_1.mp4
      ↓
FFmpeg merges scene_1.mp4 + voice.wav
      ↓
Final Video.mp4
```

---

## 10. Short-Form Video Best Practices

To maximize engagement on platforms like TikTok, YouTube Shorts, and Instagram Reels:

### Content Strategy
- **Hook in 3 seconds:** Capture attention immediately
- **Optimal length:** 15-60 seconds (sweet spot: 30-45 seconds)
- **Clear focal point:** Design for vertical mobile viewing
- **Text readability:** Large, bold fonts optimized for small screens

### Visual Guidelines
- **Safe zones:** Keep important content within central 80% of frame
- **Text placement:** Upper and lower thirds (avoid center where UI overlays appear)
- **Animation speed:** Faster pacing than traditional video
- **High contrast:** Ensure visibility on various devices

### Technical Requirements
- **Resolution:** 1080x1920 (minimum), 1440x2560 (preferred for quality)
- **Codec:** H.264 or H.265
- **Audio:** AAC, 128kbps minimum
- **File size:** < 50MB for optimal upload

---

## 11. Risks & Challenges

- LLM-generated code may fail → **need validation layer**
- Timing mismatch between visuals and narration
- Rendering time can be high
- Manim complexity for non-math topics
- Scene-to-script alignment precision
- **Vertical format constraints:** Limited horizontal space for complex diagrams
- **Attention span:** Must maintain engagement throughout entire short video

---

## 12. MVP Scope (First Version)

- ✔ Manual topic
- ✔ Manual script
- ✔ TTS generation
- ✔ LLM-generated Manim code (9:16 aspect ratio)
- ✔ Scene rendering at 1080x1920
- ✔ Final video export (MP4, optimized for mobile)
- ✔ Manual review

---

## 13. Success Metrics

- **Video Quality:** Human approval rate > 80%
- **Generation Time:** < 2 minutes per 30-second video
- **Code Success Rate:** > 90% valid Manim code on first attempt
- **Reproducibility:** 100% deterministic output for same inputs
- **Cost per Video:** < $.50 (TTS + LLM costs for short-form content)
- **Format Compliance:** 100% videos at 1080x1920 (9:16 aspect ratio)

---

## 14. Development Phases

### Phase 1: Core Pipeline (MVP)
- Basic script input
- Deepgram TTS integration
- Gemini + Manim integration (9:16 configured)
- Simple video assembly
- CLI interface

### Phase 2: Quality & Validation
- Code validation layer
- Error handling & retry logic
- Scene timing optimization
- Audio-visual sync improvements
- Short-form engagement optimization

### Phase 3: Enhanced Features
- Web UI dashboard
- Batch processing
- Style customization (vertical-optimized templates)
- Subtitle generation (mobile-friendly positioning)
- Background music integration

### Phase 4: Scale & Optimize
- Cloud deployment
- GPU rendering optimization
- Multi-user support
- Template library (short-form focused)
- API access
- Platform-specific export presets

---

## 15. Repository Structure

```
Mideos/
├── src/
│   ├── core/
│   │   ├── script_parser.py
│   │   ├── tts_generator.py
│   │   ├── visual_generator.py
│   │   └── video_assembler.py
│   ├── models/
│   │   ├── gemini_client.py
│   │   └── deepgram_client.py
│   ├── rendering/
│   │   ├── manim_executor.py
│   │   ├── code_validator.py
│   │   └── vertical_config.py
│   └── utils/
│       ├── logger.py
│       └── config.py
├── templates/
│   └── short_form/
│       ├── educational.py
│       ├── minimal.py
│       └── dynamic.py
├── tests/
├── docs/
├── examples/
├── requirements.txt
├── Dockerfile
└── README.md
```

---

## 16. Getting Started (For Developers)

### Prerequisites
- Python 3.9+
- FFmpeg installed
- Manim Community installed
- API keys: Gemini, Deepgram

### Installation
```bash
git clone https://github.com/yourorg/Mideos.git
cd Mideos
pip install -r requirements.txt
```

### Basic Usage
```python
from Mideos import VideoGenerator

generator = VideoGenerator(
    aspect_ratio="9:16",
    resolution=(1080, 1920)
)

video = generator.create(
    script="Your narration script here",
    title="Your Video Title",
    duration=30  # seconds
)

video.render()
```

---

## 17. License & Credits

- **License:** MIT
- **Animation Engine:** Manim Community (MIT)
- **TTS Provider:** Deepgram
- **LLM Provider:** Google Gemini
- **Target Platforms:** TikTok, YouTube Shorts, Instagram Reels

---

**Last Updated:** 2024  
**Version:** 1.0  
**Status:** Specification Phase  
**Format:** 9:16 Vertical (Short-Form Optimized)