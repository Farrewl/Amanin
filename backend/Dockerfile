FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app ./app
COPY train_model.py .
COPY smoke_test.py .

# Model sudah di-training & disertakan di app/models/phishing_model.pkl.
# Jika file itu tidak ada (mis. kamu hapus dari git), uncomment baris ini
# supaya image otomatis training saat build:
# RUN python train_model.py

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
