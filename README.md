# 🌿 AI Medicinal Plant Detection

An AI-powered web application that identifies medicinal plants from leaf images using Deep Learning and provides detailed medicinal information. The project combines a React frontend, FastAPI backend, and a trained AI model for accurate plant classification.

---

## 📌 Features

* 🌱 Upload a leaf image for prediction
* 📷 Capture images using a camera
* 🤖 AI-based medicinal plant detection
* 📖 View plant information and medicinal uses
* 🔍 Search medicinal plants by name
* 📱 Responsive user interface
* 🔐 User authentication
* 📧 Contact form

---

## 🛠️ Tech Stack

### Frontend

* React.js
* Vite
* Tailwind CSS
* Axios

### Backend

* FastAPI
* Python
* MongoDB
* Uvicorn

### AI & Machine Learning

* TensorFlow
* Keras
* NumPy
* OpenCV
* Pillow

---

## 📂 Project Structure

```text
AI_Project/
│
├── Frontend/                 # React Frontend
├── model/                    # Trained AI models
├── dataset/                  # Dataset (Not included in GitHub)
├── app.py                    # FastAPI server
├── requirements.txt
├── .gitignore
└── README.md
```

---

## 🚀 Installation

### 1. Clone the Repository

```bash
git clone https://github.com/hanuman808/Medicinal_Plant-Detection.git
cd Medicinal_Plant-Detection
```

---

### 2. Create Virtual Environment

```bash
python -m venv venv
```

Activate it:

**Windows**

```bash
venv\Scripts\activate
```

**Linux / macOS**

```bash
source venv/bin/activate
```

---

### 3. Install Backend Dependencies

```bash
pip install -r requirements.txt
```

---

### 4. Install Frontend Dependencies

```bash
cd Frontend
npm install
```

---

### 5. Start the Frontend

```bash
npm run dev
```

---

### 6. Start the Backend

From the project root:

```bash
uvicorn app:app --reload
```

or

```bash
python app.py
```

---

## ⚙️ Environment Variables

Create a `.env` file in the project root.

```env
MONGODB_URI=your_mongodb_connection_string
SECRET_KEY=your_secret_key
```

---

## 📸 Application Workflow

1. User uploads or captures a leaf image.
2. The image is sent to the FastAPI backend.
3. The trained AI model predicts the plant.
4. Plant details are fetched from the database.
5. The application displays:

   * Plant Name
   * Scientific Name
   * Family
   * Description
   * Medicinal Uses

---

## 📊 AI Model

The project uses a Deep Learning model trained on medicinal leaf images.

* TensorFlow / Keras
* Image Classification
* Leaf Image Recognition

---

## 📁 Dataset

The dataset used for training is not included in this repository because of its large size.

---

## 📷 Screenshots

Add screenshots here.

```
Home Page

Prediction Page

Search Page

Plant Details
```

---

## 📌 Future Improvements

* Improve model accuracy
* Support additional medicinal plants
* Real-time camera prediction
* Multilingual support
* Cloud deployment
* User prediction history

---

## 👨‍💻 Author

**Hanuman Bavane**

GitHub: https://github.com/hanuman808

---

## 📄 License

This project is developed for educational and research purposes.
