# SmartTodo 🎯

SmartTodo is a professional, production-ready offline task management application built using Python, Streamlit, Pandas, and Plotly. It utilizes local JSON files as a secure flat database, implements SHA-256 password hashing, and offers a premium visual experience using custom CSS overrides.

---

## 🌟 Key Features

*   **Secure Authentication System**: User registration, login, logout, password hashing (`hashlib.sha256`), validation for duplicates (username and email), and password strength checks.
*   **Active Task Management**: Create, edit, complete, revert, and delete tasks. Includes quick search, filter by category/priority/status, and sorting (by due date, priority, or created date).
*   **Activity History**: Retrieve deleted tasks or permanently delete them with safety verification checks.
*   **Rich Analytics Dashboard**: Dynamic Plotly charts (status distributions, monthly timeline, priority bar graphs, and category matrices), status metric panels, and recent activity logs.
*   **Responsive UI & Custom Theme**: Indigo gradient sidebars, soft rounded cards, hover animations, responsive mobile-friendly layout, and custom metrics.
*   **Reliable File-Based Storage**: Automatic directories and empty database generation with JSON parsing crash-proofing.

---

## 📂 Project Structure

```text
SmartTodo/
├── .streamlit/
│   └── config.toml         # Theme settings and server configurations
├── assets/
│   └── style.css           # Custom CSS for modern visual aesthetics
├── database/
│   ├── users.json          # User accounts storage (Auto-generated)
│   └── tasks.json          # User tasks storage (Auto-generated)
├── pages/
│   ├── 1_Dashboard.py      # Analytical metrics & Plotly graphs
│   ├── 2_Tasks.py          # Create, Edit, Complete, & Delete tasks
│   ├── 3_History.py        # Restores or permanently erases soft-deleted tasks
│   └── 4_Profile.py        # Manage user details and reset passwords
├── utils/
│   ├── auth.py             # Password hashing, validation, session controls
│   ├── database.py         # JSON load/save operations and records management
│   └── helpers.py          # UUID generators, dates, and CSS loaders
├── app.py                  # Entrypoint: Registration, login, & landing guide
├── requirements.txt        # Production dependencies list
└── README.md               # Project documentation
```

---

## 🚀 Setup and Installation

### 1. Clone or Extract the Project
Extract the workspace folders directly into your workspace.

### 2. Configure Virtual Environment (Recommended)
Open a terminal in the project directory and run:

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS / Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies
Install all package requirements using `pip`:

```bash
pip install -r requirements.txt
```

### 4. Run Application Locally
Start the local Streamlit server:

```bash
streamlit run app.py
```

Open [http://localhost:8501](http://localhost:8501) in your browser.

---

## ☁️ Deployment on Render

To deploy this application to **Render**, configure the web service with the following settings:

1.  **Environment**: `Python`
2.  **Build Command**: `pip install -r requirements.txt`
3.  **Start Command**:
    ```bash
    streamlit run app.py --server.port=$PORT --server.address=0.0.0.0
    ```
4.  *(Optional)*: Ensure persistent disks are configured if you wish users/tasks data to survive service redeployments, or link a storage volume to the `/database` directory.
