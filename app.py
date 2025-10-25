from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
import torch
import torch.nn as nn
from torchvision import transforms, models
from PIL import Image
import io
import base64
import os

app = Flask(__name__)
CORS(app)

# Class labels - ImageFolder sorts alphabetically by folder name
# Based on your notebook output, these should be in alphabetical order
CLASS_NAMES = ['Bye', 'Hello', 'No', 'Perfect', 'Thank You', 'Yes']

# Load model
device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
model = None

def load_model():
    global model
    try:
        # Load ResNet18 architecture (matching your Colab training exactly)
        model = models.mobilenet_v2(pretrained=False)  # No pretrained weights for inference
        
        # Replace the final fully-connected layer to match 6 classes
        in_features = model.classifier[1].in_features  # 512 for ResNet18
        model.classifier[1] = nn.Linear(in_features, len(CLASS_NAMES))
        
        # Check if model file exists
        model_path = 'sign_lang_V2.pth'
        if not os.path.exists(model_path):
            print(f"WARNING: {model_path} not found!")
            print("Please download it from Google Drive and place it in the project root directory.")
            return False
        
        # Load the checkpoint
        checkpoint = torch.load(model_path, map_location=device)

        #check if the checkpoint has a model_state_dict key
        if 'model_state_dict'  in checkpoint:
            model.load_state_dict(checkpoint['model_state_dict'])
            class_to_idx = checkpoint.get('class_to_idx', {})
            print(f"Model loaded successfully on Test accuracy: {checkpoint.get('test_accuracy', 'N/A')}%")
        else:
            model.load_state_dict(checkpoint)
        
        model.to(device)
        model.eval()  # Set to evaluation mode - CRITICAL!
        
        print(f"✓ Model loaded successfully on {device}!")
        print(f"✓ Model architecture: ResNet18 with {in_features} -> 6 classes")
        print(f"✓ Classes: {CLASS_NAMES}")
        return True
    except Exception as e:
        print(f"✗ Error loading model: {e}")
        import traceback
        traceback.print_exc()
        return False

# Image preprocessing - EXACTLY matching your eval_tfms from Colab
Img_Size = 224
ImageNet_mean = [0.485, 0.456, 0.406]
ImageNet_std = [0.229, 0.224, 0.225]

transform = transforms.Compose([
    transforms.Resize(256),
    transforms.CenterCrop(Img_Size),
    transforms.ToTensor(),
    transforms.Normalize(mean=ImageNet_mean, std=ImageNet_std),
])

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/predict', methods=['POST'])
def predict():
    global model
    
    if model is None:
        return jsonify({
            'success': False,
            'error': 'Model not loaded. Please ensure model file is in the project directory.'
        }), 500
    
    try:
        # Get image data from request
        data = request.json
        image_data = data['image']
        
        # Remove the data URL prefix
        if ',' in image_data:
            image_data = image_data.split(',')[1]
        
        # Decode base64 image
        image_bytes = base64.b64decode(image_data)
        image = Image.open(io.BytesIO(image_bytes)).convert('RGB')
        
        # Preprocess image
        image_tensor = transform(image).unsqueeze(0).to(device)
        
        # Make prediction - ensure model is in eval mode
        model.eval()
        with torch.no_grad():
            outputs = model(image_tensor)
            probabilities = torch.nn.functional.softmax(outputs, dim=1)
            confidence, predicted = torch.max(probabilities, 1)
            
        predicted_class = CLASS_NAMES[predicted.item()]
        confidence_score = confidence.item() * 100
        
        # Get all class probabilities
        all_probabilities = {
            CLASS_NAMES[i]: round(float(probabilities[0][i] * 100), 2)
            for i in range(len(CLASS_NAMES))
        }
        
        return jsonify({
            'success': True,
            'prediction': predicted_class,
            'confidence': round(confidence_score, 2),
            'all_probabilities': all_probabilities
        })
        
    except Exception as e:
        import traceback
        error_details = traceback.format_exc()
        print(f"Error during prediction:\n{error_details}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/health', methods=['GET'])
def health():
    return jsonify({
        'status': 'running',
        'model_loaded': model is not None,
        'device': str(device),
        'classes': CLASS_NAMES if model is not None else []
    })

if __name__ == '__main__':
    print("=" * 50)
    print("Sign Language Detection Web App")
    print("=" * 50)
    load_model()
    print("\nStarting Flask server...")
    print("Open http://localhost:5000 in your browser")
    print("=" * 50)
    app.run(debug=True, host='0.0.0.0', port=5000)