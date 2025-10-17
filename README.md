#  BeamLink – Deep Learning based Integrated Beam Alignment and Track Defect Detection for High-Speed Railway Networks

BeamLink is a Flask-powered web application capable of real-time beam alignment prediction and railway track defect detection for high-speed rail networks, leveraging deep learning architectures for beam reliability prediction and Computer Vision and ML Algorithms including CNNs and YOLO.

## Project Overview
This project enables automated monitoring of track health and beam prediction using computer vision and predictive modeling, aiming to enhance the safety and operational efficiency of high-speed railway systems.


## 🧠 Tech Stack

| Category | Technologies Used |
|-----------|------------------|
| **Frontend** | HTML, CSS, JavaScript (Flask Templates) |
| **Backend** | Python (Flask Framework) |
| **Machine Learning / CV** | TensorFlow / Keras, Scikit-learn, OpenCV |
| **Data Handling** | Pandas, NumPy, Excel Datasets |
| **Development** | Jupyter Notebook, VS Code |


## 📁 Folder Structure

```
BeamLink Project/
│
├── app.py                     # Flask app entry point
├── model.pkl                  # Trained ML model
├── rail.h5                    # Deep learning model (not uploaded due to size)
├── scaler.pkl                 # Scaler for preprocessing
│
├── /templates                 # HTML templates
│     ├── index.html
│     └── result.html
│
├── /static                    # CSS, JS, and frontend images
│     ├── style.css
│     └── assets/
│
├── /Datasets                  # Image dataset for training and testing
│     ├── train/
│     └── test/
│
├── beam_prediction.ipynb      # Model training notebook
├── track_defect_detection.ipynb
└── train_routes.xlsx          # Dataset file
```

## 🧾 Features
- 🧩 Flask-based interactive interface  
- 🧠 ML & CNN models for image-based defect detection  
- 📊 Integration of Excel datasets for structured data analysis  
- ⚙️ Modular design with clear separation of backend and frontend  
- 💾 Model and scaler files for reproducibility  


## Download the Complete Project
Due to GitHub’s 100 MB file limit, the full project including the trained model (`rail.h5`) and datasets is hosted on Google Drive.  
**Download Full Project (Google Drive) (https://drive.google.com/drive/folders/1qpf8nt9lWAq-5X9qHbXWREgEDx6aPlGr?usp=drive_link)**

## Future Enhancements
- Integration with live camera feeds for real-time track inspection
- Improved CNN accuracy using larger datasets
- Interactive dashboard for defect visualization and analytics
- Deployment on cloud (e.g., Google Cloud Run or AWS)
