from flask import Flask, request, jsonify
from flask_cors import CORS
import time
import random

app = Flask(__name__)
CORS(app)  # Enable CORS for frontend interaction

@app.route('/analyze', methods=['POST'])
def analyze():
    data = request.json
    gender = data.get('gender', 'Female')
    skin_tone = data.get('skin_tone', 'Fair')
    model = data.get('model', 'llama-3.2-90b-vision-preview')
    
    # Mock processing time
    time.sleep(2)
    
    # Mock analysis results
    palettes = {
        'Fair': [
            {'color': '#5D3FD3'}, {'color': '#E6E6FA'}, {'color': '#FFB6C1'}, {'color': '#008080'}
        ],
        'Medium': [
            {'color': '#800020'}, {'color': '#DAA520'}, {'color': '#2E8B57'}, {'color': '#F4C2C2'}
        ],
        'Olive': [
            {'color': '#FF7F50'}, {'color': '#4B0082'}, {'color': '#708238'}, {'color': '#E0B0FF'}
        ],
        'Deep': [
            {'color': '#FFD700'}, {'color': '#FFFFFF'}, {'color': '#00BFFF'}, {'color': '#B22222'}
        ]
    }
    
    recommendations = {
        'Female': f"Based on your {skin_tone} skin tone and style, we recommend: \n1. Pastel flowy dresses for a soft look.\n2. Gold accessories to complement your undertones.\n3. Experimenting with jewel tones like Emerald or Sapphire for evening wear.",
        'Male': f"Based on your {skin_tone} skin tone and style, we recommend: \n1. Neutral linen shirts for a sophisticated summer look.\n2. Dark denim paired with earthy-toned jackets.\n3. Silver or Titanium watches as a refined accessory."
    }
    
    return jsonify({
        'skin_info': f"Detected {skin_tone} skin tone with neutral undertones. {model} suggests a vibrant yet balanced approach.",
        'colorPalette': palettes.get(skin_tone, palettes['Fair']),
        'recommendations': recommendations.get(gender, "Stylish and modern pieces tailored to your profile.")
    })

if __name__ == '__main__':
    print("StyleAI Backend running on http://localhost:5000")
    app.run(port=5000)
