# 🍳 Foodie Restaurant

A responsive **restaurant website** built with Python Flask, featuring online ordering, table reservations, customer accounts and an **Admin Dashboard**.

## 🌐 Live Demo

🚀 **Visit Website:** [Foodie Restaurant](https://foodie-restaurant-lxg4.onrender.com/)

Explore the restaurant website and try its features directly in your browser.

## 📑 Table of Contents

- [Overview](#-overview)
- [Live Demo](#-live-demo)
- [Features](#-features)
- [Screenshots](#-screenshots)
- [Technologies Used](#️-technologies-used)
- [Project Structure](#-project-structure)
- [Installation and Setup](#-installation-and-setup)
- [How to Use](#️-how-to-use)
- [Deployment on Render](#-deployment-on-render)
- [Future Improvements](#-future-improvements)
- [License](#-license)
- [Author](#-author)

## 📌 Overview

Customers can browse the menu, add dishes to their cart, place **Delivery** or **Pickup** orders and book a table. Payment is by **Cash on Delivery / Pay at Restaurant**. The admin manages dishes and order status, and views reservations and contact messages.

## ✨ Features

- 🍕 **Menu:** Search and category filter for Pizza, Burgers and Pasta.
- 🛒 **Cart:** Add, remove and update quantities, saved separately for each user in the browser.
- 📦 **Orders:** Checkout, order history and a status bar (`Pending → Confirmed → Preparing → Ready → Delivered`).
- 📅 **Table Reservation:** AM/PM time selection, checked against opening hours.
- ✉️ **Contact Form:** Messages are saved in the database.
- 🖼️ **Gallery & FAQ:** Photo popup viewer and common questions.
- 👤 **Accounts:** Register, login, logout and separate customer and admin profiles.
- 🔐 **Admin Dashboard:** Statistics, add / edit / delete dishes and update order status.
- 🛡️ **Security:** Password hashing, CSRF protection and protected admin routes.
- 📱 **Responsive Design:** Works on mobile, tablet and desktop.

## 📸 Screenshots

### Home Page
![Home Page](screenshots/home.png)

### Table Reservation
![Reservation Page](screenshots/reservation.png)

### Contact Page
![Contact Page](screenshots/contact.png)

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python 3 & Flask | Backend and routing |
| Flask-SQLAlchemy & SQLite | Database |
| Flask-Login & Werkzeug | Authentication and password hashing |
| Flask-WTF | CSRF protection |
| Jinja2, HTML5 & CSS3 | Templates and styling |
| Bootstrap 5 & Bootstrap Icons | Responsive UI |
| JavaScript | Cart, search and filters |
| Gunicorn | Production server |

## 📂 Project Structure

```text
Foodie-Restaurant/
│
├── screenshots/
├── home.png
├── menu.png
├── cart.png
├── reservation.png
└── admin-dashboard.png
├── app.py              # Routes and database models
├── seed.json           # Starting menu data
├── requirements.txt    # Python dependencies
├── .env.example        # Sample environment variables
├── static/
│   ├── images/         # Favicon and images
│   └── js/cart.js      # Cart, search and filter
└── templates/          # HTML pages
```

## 🚀 Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/rrrsahil/Foodie-Restaurant.git
cd Foodie-Restaurant
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
venv\Scripts\activate
```

On Mac/Linux use `source venv/bin/activate`.

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Create a `.env` File

```env
SECRET_KEY=your-long-random-string
ADMIN_EMAIL=you@example.com
ADMIN_PASSWORD=minimum-8-characters
```

### 5. Run the App

```bash
python app.py
```

Open **http://127.0.0.1:5000** in your browser.

## 🕹️ How to Use

**Customer:** Register → choose dishes from the Menu → open the Cart → Checkout → track the order in **My Orders**.

**Admin:** Login with the `.env` email and password → **Admin Dashboard** → manage dishes and order status.

## 🌐 Deployment on Render

| Setting | Value |
|---|---|
| Build Command | `pip install -r requirements.txt` |
| Start Command | `gunicorn app:app --workers 1` |
| Environment Variables | `SECRET_KEY`, `ADMIN_EMAIL`, `ADMIN_PASSWORD` |

**Note:** SQLite data is lost on redeploy or restart without a persistent disk. To keep it, mount a disk at `/var/data` and set `DATABASE_URL=sqlite:////var/data/foodie.db`.

## 🔮 Future Improvements

- Online payment
- Offers section on the home page
- Password reset and login rate limiting
- Live order status updates

## 📄 License

This project is licensed under the [MIT License](LICENSE).

## 👨‍💻 Author

**Alok Pandit**

GitHub: [@rrrsahil](https://github.com/rrrsahil)

---

If you find this project useful, consider giving it a ⭐ on GitHub!