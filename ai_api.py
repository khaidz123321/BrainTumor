import os
import cv2
import uvicorn
import numpy as np
import tensorflow as tf
from fastapi import FastAPI, UploadFile, File, HTTPException
from contextlib import asynccontextmanager
from tensorflow.keras.models import load_model
from tensorflow.keras.applications.resnet50 import preprocess_input

# Khai báo biến toàn cục giữ model trong RAM
model = None

# quản lý vòng đời app
@asynccontextmanager
async def lifespan(app: FastAPI):
    global model
    model_path = "Braintumor10EpochsCategorical.h5"
    # kiểm tra đường dẫn + load model
    if os.path.exists(model_path):
        try:
            model = load_model(model_path)
            print(f"Model đã được nạp thành công")
        except Exception as e:
            print(f"Lỗi khi nạp model")
    else:
        print(f"Warning: Không tìm thấy file model")
    
    yield  # Sẵn sàng nhận request từ người dùng
    print("Đang đóng AI Engine và giải phóng tài nguyên...")
    del model

# Khởi tạo fastapi
app = FastAPI(
    title="Brain Tumor Detection AI Service",
    lifespan=lifespan
)

# Quản lí dự đoán
@app.post("/predict/")
async def predict(file: UploadFile = File(...)):
    if model is None:
        raise HTTPException(status_code=500, detail="Model chưa được nạp.")

    try:
        # Đọc dữ liệu ảnh
        contents = await file.read()
        nparr = np.frombuffer(contents, np.uint8)
        image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

        if image is None:
            raise HTTPException(status_code=400, detail="File ảnh không hợp lệ")

        # Tiền xử lý ảnh (copy)
        image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        image_resized = cv2.resize(image_rgb, (224, 224))
        img_array = np.array(image_resized, dtype=np.float32)
        img_array = np.expand_dims(img_array, axis=0)
        img_ready = preprocess_input(img_array)

        # Dự đoán
        predictions = model.predict(img_ready)
        res_idx = np.argmax(predictions[0])
        confidence = float(np.max(predictions[0]))
        result_label = "Normal" if res_idx == 0 else "Brain Tumor"

        return {
            "prediction": result_label,
            "confidence": f"{confidence * 100:.2f}%",
            "status": "success"
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Lỗi xử lý: {str(e)}")

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)