import os
import cv2
import numpy as np
import base64
from io import BytesIO
from PIL import Image
from flask import Flask, request, jsonify, render_template_string
from flask_cors import CORS
from dotenv import load_dotenv
from groq import Groq

# 1. Configuration & Setup
load_dotenv()
groq_client = Groq(api_key=os.getenv("GROQ_API_KEY"))

app = Flask(__name__)
CORS(app)

# 2. HTML Frontend (Integrated)
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>StyleAI — AI Fashion Advisor</title>
  <style>
    :root {
      --clr-bg-start: #FFDAB9; --clr-bg-end: #E6E6FA;
      --clr-gold: #C9A84C; --clr-gold-light: #e0c778; --clr-gold-dark: #a88a38;
      --clr-text: #2d2d2d; --clr-text-muted: #6e6e6e; --clr-white: #ffffff;
      --clr-card-bg: rgba(255, 255, 255, 0.55); --clr-glass-border: rgba(255, 255, 255, 0.45);
      --clr-drop-zone-bg: rgba(255, 255, 255, 0.35); --clr-overlay: rgba(30, 20, 15, 0.85);
      --radius-sm: 8px; --radius-md: 14px; --radius-lg: 22px;
      --transition: 0.3s cubic-bezier(.4, 0, .2, 1);
    }
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body {
      font-family: 'Inter', sans-serif;
      background: linear-gradient(135deg, var(--clr-bg-start) 0%, var(--clr-bg-end) 100%);
      min-height: 100vh; color: var(--clr-text);
    }
    .app-container { display: grid; grid-template-columns: 280px 1fr; min-height: 100vh; }
    .sidebar { background: rgba(255, 255, 255, 0.5); backdrop-filter: blur(20px); border-right: 1px solid var(--clr-glass-border); padding: 32px 22px; }
    .gold { color: var(--clr-gold); }
    .panel { background: var(--clr-card-bg); border: 1px solid var(--clr-glass-border); border-radius: var(--radius-md); padding: 18px; margin-bottom: 18px; }
    .swatch-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }
    .swatch { display: flex; flex-direction: column; align-items: center; gap: 5px; padding: 12px 6px; cursor: pointer; border: 2px solid transparent; border-radius: var(--radius-sm); background: rgba(255, 255, 255, 0.45); }
    .swatch.active { border-color: var(--clr-gold); background: rgba(201, 168, 76, 0.08); }
    .swatch-circle { width: 30px; height: 30px; border-radius: 50%; border: 1px solid #ccc; }
    .main-content { padding: 48px 40px; max-width: 900px; margin: 0 auto; width: 100%; }
    .drop-zone { border: 2.5px dashed var(--clr-gold); border-radius: var(--radius-lg); padding: 48px; text-align: center; cursor: pointer; background: var(--clr-drop-zone-bg); }
    .analyze-btn { margin-top: 20px; padding: 14px 36px; background: linear-gradient(135deg, var(--clr-gold), var(--clr-gold-dark)); color: white; border: none; border-radius: 50px; cursor: pointer; font-weight: 600; width: 100%; }
    .hidden { display: none !important; }
    .reco-block { background: var(--clr-card-bg); padding: 24px; border-radius: var(--radius-lg); margin-top: 20px; }
    .palette-chip { height: 40px; flex: 1; border-radius: 6px; }
    .loading-overlay { position: fixed; inset: 0; background: var(--clr-overlay); display: flex; align-items: center; justify-content: center; z-index: 1000; color: white; }
  </style>
</head>
<body>
  <div id="loadingOverlay" class="loading-overlay hidden">
    <div><h2>AI is Analyzing...</h2></div>
  </div>

  <div class="app-container">
    <aside class="sidebar">
      <h1>Style<span class="gold">AI</span></h1>
      <div class="panel">
        <p>Skin Tone Fallback</p>
        <div class="swatch-grid">
            <button class="swatch active" data-tone="Fair"><span class="swatch-circle" style="background:#FFE0C4"></span>Fair</button>
            <button class="swatch" data-tone="Medium"><span class="swatch-circle" style="background:#D2AA82"></span>Medium</button>
            <button class="swatch" data-tone="Olive"><span class="swatch-circle" style="background:#B49B6E"></span>Olive</button>
            <button class="swatch" data-tone="Deep"><span class="swatch-circle" style="background:#785037"></span>Deep</button>
        </div>
      </div>
    </aside>

    <main class="main-content">
      <div id="uploadSection">
        <h2>Upload Your Photo</h2>
        <div class="drop-zone" id="dropZone">
          <p id="dropText">Click or Drag Image Here</p>
          <img id="previewImage" class="hidden" style="max-width: 100%; height: 200px; border-radius: 10px;"/>
          <input type="file" id="fileInput" hidden accept="image/*" />
        </div>
        <button class="analyze-btn" id="analyzeBtn" disabled>Analyze Style</button>
      </div>

      <div id="recommendations" class="hidden">
        <div class="reco-block"><h3>📊 Analysis</h3><p id="skinInfo"></p></div>
        <div class="reco-block"><h3>🎨 Palette</h3><div id="paletteRow" style="display:flex; gap:10px;"></div></div>
        <div class="reco-block"><h3>✨ Suggestions</h3><div id="recoText" style="white-space: pre-wrap;"></div></div>
        <button class="analyze-btn" onclick="location.reload()">Try Again</button>
      </div>
    </main>
  </div>

  <script>
    const $ = s => document.querySelector(s);
    let uploadedFile = null;
    let selectedTone = 'Fair';

    // Skin tone selection logic
    document.querySelectorAll('.swatch').forEach(btn => {
      btn.onclick = () => {
        document.querySelectorAll('.swatch').forEach(s => s.classList.remove('active'));
        btn.classList.add('active');
        selectedTone = btn.dataset.tone;
      };
    });

    $('#dropZone').onclick = () => $('#fileInput').click();
    $('#fileInput').onchange = (e) => {
      const file = e.target.files[0];
      if (file) {
        uploadedFile = file;
        const reader = new FileReader();
        reader.onload = (ev) => {
          $('#previewImage').src = ev.target.result;
          $('#previewImage').classList.remove('hidden');
          $('#dropText').classList.add('hidden');
          $('#analyzeBtn').disabled = false;
        };
        reader.readAsDataURL(file);
      }
    };

    $('#analyzeBtn').onclick = async () => {
      $('#loadingOverlay').classList.remove('hidden');
      const base64 = $('#previewImage').src.split(',')[1];

      try {
        const res = await fetch('/analyze', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ image: base64, skin_tone: selectedTone })
        });
        const data = await res.json();
        
        $('#loadingOverlay').classList.add('hidden');
        $('#uploadSection').classList.add('hidden');
        $('#recommendations').classList.remove('hidden');
        
        $('#skinInfo').textContent = data.skin_info;
        $('#recoText').textContent = data.recommendations;
        $('#paletteRow').innerHTML = data.colorPalette.map(c => `<div class="palette-chip" style="background:${c.color}"></div>`).join('');
      } catch (err) {
        alert("Error analyzing image.");
        $('#loadingOverlay').classList.add('hidden');
      }
    };
  </script>
</body>
</html>
"""

# 3. AI & Image Processing Logic
def detect_skin_tone(image_pil):
    """Detects skin tone from face region."""
    image = cv2.cvtColor(np.array(image_pil), cv2.COLOR_RGB2BGR)
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
    faces = face_cascade.detectMultiScale(gray, 1.1, 5)

    if len(faces) == 0:
        return "Unknown", (0, 0, 0)

    x, y, w, h = faces[0]
    face_region = cv2.cvtColor(image[y:y+h, x:x+w], cv2.COLOR_BGR2RGB)
    avg_color = np.mean(face_region.reshape(-1, 3), axis=0)
    brightness = np.mean(avg_color)

    if brightness > 200: tone = "Fair"
    elif brightness > 160: tone = "Medium"
    elif brightness > 120: tone = "Olive"
    else: tone = "Deep"
    
    return tone, avg_color.astype(int)

def generate_styling(skin_tone):
    """Generates styling advice via Groq AI."""
    prompt = f"Professional Stylist: Provide clothing colors, outfit styles, and accessories for a {skin_tone} skin tone."
    response = groq_client.chat.completions.create(
        model="llama-3.2-90b-vision-preview",
        messages=[{"role": "user", "content": prompt}]
    )
    return response.choices[0].message.content

# 4. Routes
@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/analyze', methods=['POST'])
def analyze():
    data = request.json
    image_bytes = base64.b64decode(data['image'])
    image_pil = Image.open(BytesIO(image_bytes)).convert('RGB')
    
    detected_tone, rgb = detect_skin_tone(image_pil)
    tone_to_use = detected_tone if detected_tone != "Unknown" else data.get('skin_tone', 'Fair')
    
    recommendations = generate_styling(tone_to_use)
    
    palettes = {
        "Fair": ["#E6E6FA", "#FFDAB9", "#F08080", "#20B2AA"],
        "Medium": ["#DAA520", "#8B4513", "#556B2F", "#BC8F8F"],
        "Olive": ["#556B2F", "#BDB76B", "#CD853F", "#8B4513"],
        "Deep": ["#800000", "#4B0082", "#000080", "#B8860B"]
    }
    
    return jsonify({
        "skin_info": f"Detected: {detected_tone} (RGB: {list(rgb)})",
        "recommendations": recommendations,
        "colorPalette": [{"color": c} for c in palettes.get(tone_to_use, ["#ccc"])]
    })

if __name__ == '__main__':
    app.run(port=5000, debug=True)
