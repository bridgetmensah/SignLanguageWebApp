
# ✋ Sign Language Detection Web App

A real-time sign language detection web application that uses your webcam to detect six different sign language gestures using a PyTorch ResNet18 model.

## 🧠 Supported Gestures
- Bye
- Hello
- No
- Perfect
- Thank You
- Yes

## 🌟 Features
- Real-time webcam capture
- ResNet18-based deep learning model
- Beautiful, modern UI with confidence scores
- Probability visualization for all classes

## ⚙️ Setup Instructions

### 1. Clone the Repository
```bash
git clone <your-repo-url>
cd SignLanguageWebApp
```

### 2. Create Virtual Environment
```bash
python -m venv venv
# Windows
venv\Scripts\activate
# Mac/Linux
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Download Model
Download the trained model file from Google Drive:

🔗 [Download Model](https://drive.google.com/file/d/1kykGRbVC5CukG8J1V_n3DeodXbe3PxuT/view?usp=drive_link)  
📄 Save as: `sign_lang_demo1 (1).pth`  
📁 Location: Project root directory

Or use the helper script:
```bash
python download_model.py
```

### 5. Run the Application
```bash
python app.py
```

### 6. Access the Application
Open your web browser and navigate to:  
[http://localhost:5000](http://localhost:5000)

### 7. Usage
1. Click **Start Camera** to activate your webcam  
2. Position your hand to show a sign language gesture  
3. Click **Capture & Detect** to capture the frame and get a prediction  
4. View the detected gesture, confidence score, and probability distribution
```
author: Bridget
created as part of a sign language detection project