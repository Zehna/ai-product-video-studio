# Stage 5 — Product Detail Prompt Engineering (`04_prompts.json`)

The #1 failure in AI product video is **product hallucination**: labels scramble, bottle shapes morph, caps duplicate, and textures turn into glossy plastic CGI. Solve this with a mandatory **Product Anchor** + **Model-Specific Prompt Templates**.

## 1. The Mandatory Product Anchor Block (Visual Invariants)
Before writing any shot prompt, lock these 5 invariants into `04_prompts.json -> product_anchor`:
1. **`shape_silhouette`**: Exact geometry and scale relative to a human hand (e.g., *"compact 250ml cylindrical amber apothecary glass bottle, ~18cm tall, matte black ribbed screw cap"*).
2. **`materials`**: Real physical light response (*"frosted matte glass"*, *"brushed anodized aluminum"*, *"textured cotton paper label"*, *"condensation droplets"*).
3. **`color_palette`**: Exact hex / color anchors for bottle, cap, label background, and typography.
4. **`exact_label_text`**: Verbatim words printed on the front face (keep <= 5 short words for crisp legibility in video models).
5. **`negative_prompt`**: Always forbid: `"warped label text, misspelled brand, melted packaging, extra fingers, plastic CGI skin, ring light glare, watermark"`.

---

## 2. First-Frame Keyframe Prompting (Nano Banana / Imagen / Flux / GPT Image)

### Mode A: Authentic iPhone UGC Realism (Anti-AI-Look)
Use this pre-prompt when the shot features a real person/desk/lifestyle moment:
```text
Raw iPhone 15 Pro candid photo, f/1.8 shallow depth of field, subtle natural sensor grain.
Natural skin pores and flyaway hairs, practical window/lamp lighting (never studio ring light),
authentic everyday desk/kitchen clutter, unposed mid-moment framing.
Product invariant: [insert shape_silhouette + materials + exact_label_text].
Negative: CGI, 3D render, airbrushed skin, symmetrical model face, ring light, stock photo, warped text.
```

### Mode B: Commercial Studio Macro / Beauty Keyframe
Use when showcasing pure product craftsmanship:
```text
9:16 vertical commercial product photography of [insert shape_silhouette + materials],
front label clearly reading "[exact_label_text]" centered and sharp.
Sculpted warm directional rim lighting on dark textured stone/wood surface,
crisp micro-details (condensation/brushed metal/embossed seal), 85mm macro lens fidelity.
Negative: [negative_prompt].
```

---

## 3. Video Motion Prompts (Per-Engine Rules)

### Seedance 2.0 (Higgsfield / MuAPI)
- **Best Mode**: Elements-first (`<<<product_id>>>` + `<<<creator_id>>>`) OR Keyframe Pinning (`start_image` = verified product frame).
- **Prompt Rule**: Minimum 2 full sentences specifying **subject motion + camera trajectory + lighting interaction + label lock**:
  > *"Smooth macro push-in onto [product], warm golden sunlight sweeping across glass condensation droplets while keeping the front paper label flat, legible, and undistorted. Realistic physical reflections, 24fps commercial motion."*

### Sora 2 (A-Roll Talking / Sensory Action)
Use Sora 2's 6-field structured format (never prose walls):
```text
Camera: handheld iPhone 15 Pro close-up propped at desk height, subtle natural micro-shake.
Subject: hand lifts [product] toward natural window light, slight natural pause before speaking.
Dialogue: "[exact short line]", natural conversational cadence, synced lips.
Audio: quiet indoor room tone, soft glass/cap contact sound, no background music, phone mic quality.
Environment & light: late afternoon window side-light, muted natural colors, soft shadows.
Style & mood: authentic candid creator clip, unpolished, zero studio glare.
```

### Kling 2.6 / 3.0 (Product B-Roll & Texture Shots)
- Always pass an environment-matched start frame (`I2V`) so colors/lighting match A-roll.
- Keep motion focused on ONE physical event (pour, cap twist, steam rise, gentle camera orbit) so packaging stays geometrically locked.

### Veo 3.1 (Physics & Audio-Visual Immersion)
- Describe physical refraction, liquid/particle dynamics, and native environmental audio in one clean cinematic 9:16 direction.

### Wan 2.1 / 2.2 (Open-Source Local / ComfyUI)
- Pair strong positive material physics (`"refractive amber glass, slow viscous pour, physical droplets"`) with explicit distortion negative tokens and `480p/720p` I2V image conditioning for label fidelity.

## 4. App / SaaS UI Golden Rule
Generative video models hallucinate garbled UI text. **Never generate app screens with video AI.** Capture real screen recordings or screenshots and use `motion-showcase` or `hybrid-ai-broll` (`scripts/assemble_hybrid_mp4.py`)!
