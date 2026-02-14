import os
import cv2
import numpy as np
import gradio as gr
from dotenv import load_dotenv
from groq import Groq
import base64
from io import BytesIO
from PIL import Image

# -----------------------------
# Load Groq API key
# -----------------------------
load_dotenv()
groq_client = Groq(api_key=os.getenv("GROQ_API_KEY"))

# -----------------------------
# Skin Tone Detection
# -----------------------------
def detect_skin_tone(image):
    # Convert PIL Image to OpenCV scale
    image = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)
    image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)

    face_cascade = cv2.CascadeClassifier(
        cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
    )

    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    faces = face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5)

    if len(faces) == 0:
        return "Unknown", (0, 0, 0)

    x, y, w, h = faces[0]
    face_region = image_rgb[y:y+h, x:x+w]

    avg_color = np.mean(face_region.reshape(-1, 3), axis=0)
    r, g, b = avg_color.astype(int)

    brightness = np.mean(avg_color)

    if brightness > 200:
        category = "Fair"
    elif brightness > 160:
        category = "Medium"
    elif brightness > 120:
        category = "Olive"
    else:
        category = "Deep"

    return category, (r, g, b)

# -----------------------------
# AI Styling (Groq Models)
# -----------------------------
def generate_styling(skin_tone, gender, model_name):
    prompt = f"""
You are a professional fashion stylist.

User Profile:
Skin Tone: {skin_tone}
Gender: {gender}

Provide:
- Dress codes (Formal, Business, Casual, Party)
- Outfit suggestions (tops, bottoms, shoes)
- Hairstyle recommendations
- Accessories
- Primary, secondary, accent colors
- Explanation why they suit this skin tone

Keep response clear and structured.
"""

    response = groq_client.chat.completions.create(
        model=model_name,
        messages=[{"role": "user", "content": prompt}],
        max_tokens=800,
        temperature=0.7,
    )

    return response.choices[0].message.content

# -----------------------------
# Main Function
# -----------------------------
def style_ai(image, gender, model_name):
    if image is None:
        return "Please upload an image.", "", ""

    skin_tone, rgb = detect_skin_tone(image)

    if skin_tone == "Unknown":
        return "Face not detected. Please upload a clear frontal image.", "", ""

    print(f"📡 Calling Groq API with model: {model_name}")

    recommendations = generate_styling(skin_tone, gender, model_name)

    shopping_links = f"""
🛒 Curated Shopping Links:
Amazon: https://www.amazon.in/s?k={skin_tone}+{gender}+fashion
Myntra: https://www.myntra.com/{skin_tone}-{gender}
Zara: https://www.zara.com/in/
"""

    skin_info = f"Detected Skin Tone: {skin_tone}\nRGB: {rgb}\nModel Used: {model_name}"

    return skin_info, recommendations, shopping_links

# -----------------------------
# Custom CSS for UI
# -----------------------------
custom_css = """
:root {
  --clr-bg-start: #FFDAB9;
  --clr-bg-end: #E6E6FA;
  --clr-gold: #C9A84C;
  --clr-text: #2d2d2d;
  --clr-white: #ffffff;
}
body, .gradio-container {
  background: linear-gradient(135deg, var(--clr-bg-start) 0%, var(--clr-bg-end) 100%) !important;
  font-family: 'Inter', sans-serif !important;
}
.sidebar { background: rgba(255, 255, 255, 0.5) !important; backdrop-filter: blur(20px); }
.logo h1 { color: var(--clr-text); }
.gold { color: var(--clr-gold); }
.analyze-btn {
  background: linear-gradient(135deg, var(--clr-gold), #a88a38) !important;
  color: white !important;
  border-radius: 50px !important;
  box-shadow: 0 4px 18px rgba(201, 168, 76, 0.3) !important;
}
"""

with gr.Blocks(css=custom_css, title="StyleAI - AI Fashion Advisor") as demo:
    gr.HTML("""
        <div style="text-align: center; padding: 20px;">
            <h1 style="font-family: 'Playfair Display', serif; font-size: 2.5rem;">Style<span style="color: #C9A84C;">AI</span></h1>
            <p style="color: #6e6e6e; text-transform: uppercase; letter-spacing: 1px;">Personalized Fashion AI</p>
        </div>
    """)
    
    with gr.Row():
        with gr.Column(scale=1):
            image_input = gr.Image(type="pil", label="Upload Your Photo")
            gender_input = gr.Radio(["Male", "Female"], label="Select Gender", value="Female")
            model_input = gr.Dropdown(
                ["llama-3.3-70b-versatile", "llama-3.2-90b-vision-preview"],
                value="llama-3.3-70b-versatile",
                label="Choose AI Model"
            )
            analyze_button = gr.Button("Analyze My Style", elem_classes="analyze-btn")

        with gr.Column(scale=1):
            skin_output = gr.Textbox(label="📊 Skin Tone Analysis")
            recommendation_output = gr.Textbox(label="✨ AI Styling Recommendations", lines=10)
            shopping_output = gr.Textbox(label="🛒 Shopping Links")

    analyze_button.click(
        style_ai,
        inputs=[image_input, gender_input, model_input],
        outputs=[skin_output, recommendation_output, shopping_output]
    )

if __name__ == "__main__":
    demo.launch()
