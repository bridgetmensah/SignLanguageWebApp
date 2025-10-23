"""
Script to download the model file from Google Drive.
Run this after cloning the repository.
"""

import os

MODEL_URL = "https://drive.google.com/file/d/1kykGRbVC5CukG8J1V_n3DeodXbe3PxuT/view?usp=drive_link"
MODEL_NAME = "sign_lang_demo1 (1).pth"

print("=" * 60)
print("Sign Language Model Download")
print("=" * 60)
print(f"\nPlease download the model file from:")
print(f"\n{MODEL_URL}\n")
print(f"Save it as: {MODEL_NAME}")
print(f"Place it in: {os.getcwd()}")
print("\nAlternatively, use gdown:")
print(f"pip install gdown")
print(f"gdown 1kykGRbVC5CukG8J1V_n3DeodXbe3PxuT -O '{MODEL_NAME}'")
print("=" * 60)