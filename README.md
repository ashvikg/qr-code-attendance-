# qr-code-attendance-system 

# 🤖 AI ERP Attendance System

An **AI-powered ERP Attendance System** built using **Flask, Python, OpenCV, Face Recognition, and QR Code Technology**.
This system allows students to mark attendance using **Live QR Scan** or **AI Face Recognition**, while admins manage attendance through a modern dashboard.

---

## 🚀 Features

### 👨‍🎓 Student Panel

* Secure Student Login
* QR Code Attendance
* AI Face Recognition Attendance
* Student Dashboard with Attendance %
* Profile Page with Attendance History
* AI Analytics Charts

### 🧑‍💼 Admin Panel

* Admin Login
* Generate Secure Expiring QR Codes
* Live Attendance Table
* CSV Export
* Student Management
* Analytics Dashboard

### 🤖 AI Features

* Live Camera Face Recognition
* Anti-Duplicate Attendance Logic
* Expiring QR Security
* AI vs QR Analytics

---

## 🛠️ Technologies Used

* Python
* Flask
* SQLite3
* OpenCV
* face_recognition
* Chart.js
* Bootstrap 5
* HTML / CSS / JavaScript

---

## 📂 Project Structure

```
project/
│
├── app.py
├── attendance.db
├── README.md
│
├── faces/
├── static/
│   └── qr_codes/
│
└── templates/
    ├── index.html
    ├── login.html
    ├── dashboard.html
    ├── admin_dashboard.html
    ├── analytics.html
    ├── profile.html
    └── scan.html
```

---

## ⚙️ Installation

### 1️⃣ Clone Project

```
git clone <your-project>
cd project
```

### 2️⃣ Install Requirements

```
pip install flask opencv-python face_recognition qrcode pillow
```

### 3️⃣ Run Application

```
python app.py
```

Open:

```
http://127.0.0.1:5000
```

---

## 🔐 Default Login

### Student

```
ID: STU001
Password: 123
```

### Admin

```
Username: admin
Password: admin123
```

---

## 📊 Analytics

The system includes:

* AI vs QR Attendance Chart
* Daily Attendance Graph
* Monthly Attendance Graph

---

## 🧠 AI Attendance Flow

1. Student opens AI Scan
2. Camera detects face
3. Face matched from `/faces` folder
4. Attendance saved if not duplicate

---

## 🛡️ Security Features

* Session-based login
* Expiring QR codes
* Anti-duplicate attendance logic
* Role-based dashboards

---

## 📌 Future Improvements

* Real-Time Attendance (SocketIO)
* Teacher Role System
* Mobile PWA Support
* AI Anti-Spoof Detection

---

## 👨‍💻 Author

Developed as an **AI ERP Attendance System** project using modern web + AI technologies.
