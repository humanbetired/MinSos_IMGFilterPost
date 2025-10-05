import tensorflow as tf
import numpy as np
from tensorflow.keras.models import load_model
from tensorflow.keras.preprocessing import image
from PIL import Image
import os
import time
import base64
import io

model_path = os.path.join(os.path.dirname(__file__), 'model.h5')
model = load_model(model_path)

def is_gambling_ad(img_path):
    start_time = time.time()
    
    img = Image.open(img_path).convert('RGB')  # Buka gambar dan konversi ke RGB
    img = img.resize((224, 224))  # Ubah ukuran ke 224x224
    img_array = image.img_to_array(img)
    img_array = np.expand_dims(img_array, axis=0) / 255.0  # Normalisasi
    
    # Prediksi
    prediction = model.predict(img_array)[0][0]
    end_time = time.time()
    
    analysis_time = end_time - start_time
    print(f"[DEBUG] Nilai prediksi (probabilitas): {prediction:.4f}")
    print(f"[DEBUG] Waktu analisis: {analysis_time:.3f} detik")
    
    # Label berdasarkan threshold 0.4 (sesuai kode pertama)
    label = "Judol" if prediction < 0.4 else "Bukan Judol"
    
    # Jika bukan judi, siapkan gambar dalam format base64 (sesuai kode pertama)
    image_data = None
    if label == "Bukan Judol":
        buffered = io.BytesIO()
        img.save(buffered, format="PNG")
        img_base64 = base64.b64encode(buffered.getvalue()).decode('utf-8')
        image_data = f"data:image/png;base64,{img_base64}"
    
    return label, float(prediction), image_data, analysis_time