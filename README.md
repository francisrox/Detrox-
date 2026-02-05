<<<<<<< HEAD
# 🔐 Secure Defense Procurement & Vendor Transparency System

A blockchain-backed procurement platform ensuring transparency, accountability, and integrity in defense procurement processes.

## 🎯 Problem Statement

Traditional procurement systems lack transparency and are vulnerable to manipulation. This system addresses these challenges by implementing:
- **Immutable Audit Trails** via blockchain-style logging
- **Multi-Level Approval Workflows** with digital signatures
- **Role-Based Access Control** (RBAC) for 7 different user types
- **Document Integrity Verification** using SHA-256 hashing
- **Transparent Evaluation Process** with locked scores

## 🚀 Live Demo

**Demo URL:** `http://localhost:5000` (Run locally - see Installation below)

### 🔑 Demo Credentials

| Role | Username | Password | Description |
|------|----------|----------|-------------|
| **Vendor** | `vendor1` | `demo123` | Submit and manage bids |
| **Evaluator** | `evaluator1` | `demo123` | Score and evaluate bids |
| **Technical Approver** | `tech_approver` | `demo123` | Technical approval stage |
| **Financial Approver** | `finance_approver` | `demo123` | Financial approval stage |
| **Security Approver** | `security_approver` | `demo123` | Security approval stage |
| **Auditor** | `auditor1` | `demo123` | View blockchain audit logs |
| **Admin** | `admin1` | `demo123` | System administration |

## ✨ Key Features

### 🔐 Security & Integrity
- **Blockchain-Style Audit Log**: Every action is recorded with hash chaining
- **Document Hashing**: SHA-256 verification for all uploaded files
- **Digital Signatures**: Cryptographic signatures for approvals
- **Tamper Detection**: Automatic detection of any data manipulation
- **CSRF Protection**: Secure forms with token validation

### 👥 Role-Based Access Control (RBAC)
- **7 User Roles**: Vendor, Evaluator, Technical/Financial/Security Approvers, Auditor, Admin
- **Granular Permissions**: Each role has specific access rights
- **Secure Authentication**: bcrypt password hashing

### 📋 Bid Management
- **Draft & Submit**: Create bids as drafts, submit when ready
- **Version Control**: Automatic versioning on every update
- **File Uploads**: Support for PDF, DOCX, images (max 10MB)
- **Status Tracking**: DRAFT → SUBMITTED → UNDER_EVALUATION → APPROVED/REJECTED

### ⭐ Evaluation System
- **Multi-Criteria Scoring**: 4 criteria (Technical, Financial, Experience, Compliance)
- **Score Locking**: Prevent modifications after finalization
- **Visual Progress Bars**: Clear score visualization
- **Comment Tracking**: Detailed feedback from evaluators

### ✅ Multi-Level Approval Workflow
- **Sequential Approval**: Technical → Financial → Security
- **Approve/Reject**: With mandatory comments
- **Approval Timeline**: Visual representation of approval history
- **Status Enforcement**: Automatic bid status updates

### 🔍 Audit & Transparency
- **Complete History**: View all actions for any entity
- **Blockchain Verification**: Verify chain integrity
- **User Activity Logs**: Track all user actions
- **Export Capability**: Download audit reports

## 🛠️ Technology Stack

### Backend
- **Framework**: Flask 3.0.0
- **Database**: SQLAlchemy with SQLite (production: PostgreSQL)
- **Authentication**: Flask-Login, bcrypt
- **Security**: Flask-WTF (CSRF), Werkzeug

### Frontend
- **Templates**: Jinja2
- **Styling**: Custom CSS with responsive design
- **UI/UX**: Modern, professional interface with Indian Rupee (₹) currency

### Core Technologies
- **Python**: 3.10+
- **Hash Algorithm**: SHA-256 for blockchain and documents
- **File Storage**: Secure local storage with validation

## 📦 Installation

### Prerequisites
- Python 3.10 or higher
- pip (Python package manager)
- Git

### Step-by-Step Setup

1. **Clone the Repository**
```bash
git clone <repository-url>
cd Secure_Defense_Procurement
```

2. **Create Virtual Environment**
```bash
cd secure_procurement
python -m venv venv
```

3. **Activate Virtual Environment**
```bash
# Windows
.\venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

4. **Install Dependencies**
```bash
pip install -r requirements.txt
```

5. **Configure Environment**
```bash
# Create .env file (already exists with default values)
# Modify if needed:
# - SECRET_KEY
# - DATABASE_URL
# - UPLOAD_FOLDER
```

6. **Initialize Database**
```bash
python init_db.py
```

This creates:
- Database schema
- Demo users for all 7 roles
- Verified vendor account

7. **Run the Application**
```bash
python run.py
```

8. **Access the Application**
Open browser and navigate to: `http://localhost:5000`

## 📖 User Guide

### Complete Workflow Example

#### 1️⃣ Vendor Submits Bid
1. Login as `vendor1` / `demo123`
2. Navigate to **Bids** → **Create New Bid**
3. Fill in:
   - Title: "Supply of Advanced Radar Systems"
   - Description: Detailed specifications
   - Price: ₹125,000,000.00
   - Upload supporting documents (optional)
4. Click **Save as Draft**
5. Review bid details
6. Click **Submit Bid** (status changes to SUBMITTED)

#### 2️⃣ Evaluator Scores Bid
1. Logout and login as `evaluator1` / `demo123`
2. Navigate to **Evaluations**
3. Click **Evaluate** on the submitted bid
4. Score each criterion (0-25 each):
   - Technical Capability: 22/25
   - Financial Viability: 20/25
   - Experience & Track Record: 23/25
   - Compliance & Documentation: 24/25
   - **Total**: 89/100 (auto-calculated)
5. Add comments and recommendations
6. Click **Submit Evaluation**
7. Click **Lock Evaluation** to finalize

#### 3️⃣ Technical Approval
1. Login as `tech_approver` / `demo123`
2. Navigate to **Approvals**
3. Click **Review** on the bid
4. Review bid details and evaluation scores
5. Select **✅ Approve** or **❌ Reject**
6. Add justification comments
7. Click **Submit Decision**

#### 4️⃣ Financial Approval
1. Login as `finance_approver` / `demo123`
2. Follow same process as Technical Approval
3. Review previous approvals in timeline

#### 5️⃣ Security Approval (Final)
1. Login as `security_approver` / `demo123`
2. Complete final approval
3. Bid status changes to **APPROVED** or **REJECTED**

#### 6️⃣ Audit Verification
1. Login as `auditor1` / `demo123`
2. Navigate to **Audit**
3. View complete blockchain history
4. Verify hash chain integrity
5. Export audit reports

#### 7️⃣ Admin Oversight
1. Login as `admin1` / `demo123`
2. View system statistics
3. Monitor all activities
4. Check system health and blockchain integrity

## 📁 Project Structure

```
secure_procurement/
├── app/
│   ├── __init__.py              # Flask app factory
│   ├── models/                  # Database models
│   │   ├── user.py             # User model with 7 roles
│   │   ├── vendor.py           # Vendor profile
│   │   ├── bid.py              # Bid with versioning
│   │   ├── evaluation.py       # Evaluation scores
│   │   ├── approval.py         # Multi-level approvals
│   │   └── blockchain.py       # Blockchain audit log
│   ├── routes/                  # API endpoints
│   │   ├── auth_routes.py      # Authentication
│   │   ├── vendor_routes.py    # Vendor management
│   │   ├── bid_routes.py       # Bid CRUD operations
│   │   ├── evaluation_routes.py # Evaluation system
│   │   ├── approval_routes.py  # Approval workflow
│   │   ├── audit_routes.py     # Audit dashboard
│   │   └── admin_routes.py     # Admin panel
│   ├── services/                # Business logic
│   │   ├── auth_service.py     # Authentication logic
│   │   ├── vendor_service.py   # Vendor operations
│   │   ├── bid_service.py      # Bid management
│   │   ├── evaluation_service.py # Evaluation logic
│   │   ├── approval_service.py # Approval workflow
│   │   └── blockchain_service.py # Blockchain operations
│   ├── templates/               # HTML templates
│   │   ├── base.html           # Base template
│   │   ├── auth/               # Login, register
│   │   ├── vendor/             # Vendor dashboard
│   │   ├── bid/                # Bid management
│   │   ├── evaluation/         # Evaluation interface
│   │   ├── approval/           # Approval screens
│   │   ├── auditor/            # Audit dashboard
│   │   └── admin/              # Admin panel
│   ├── static/
│   │   ├── css/style.css       # Custom styles
│   │   └── js/main.js          # JavaScript
│   └── utils/
│       └── decorators.py       # RBAC decorators
├── uploads/                     # Uploaded documents
├── .env                         # Environment variables
├── config.py                    # Configuration
├── init_db.py                   # Database initialization
├── run.py                       # Application entry point
└── requirements.txt             # Python dependencies
```

## 🔒 Security Features

1. **Password Security**: bcrypt hashing with salt
2. **CSRF Protection**: Token-based form validation
3. **File Validation**: Type and size restrictions
4. **SQL Injection Prevention**: SQLAlchemy ORM
5. **XSS Protection**: Jinja2 auto-escaping
6. **Session Security**: Secure cookie configuration
7. **Hash Verification**: SHA-256 for all critical data

## 🎨 Design Highlights

- **Modern UI**: Clean, professional interface
- **Responsive Design**: Works on desktop, tablet, mobile
- **Visual Feedback**: Status badges, progress bars, timelines
- **Indian Currency**: All amounts in ₹ (Rupees)
- **Color Coding**: Status-based color schemes
- **Accessibility**: Clear navigation and labeling

## 🧪 Testing

### Manual Testing Checklist
- [ ] User registration and login
- [ ] Vendor profile creation and verification
- [ ] Bid creation, update, and submission
- [ ] Evaluation scoring and locking
- [ ] Multi-level approval workflow
- [ ] Blockchain integrity verification
- [ ] Role-based access control
- [ ] File upload and hash verification

### Test Data
- Pre-populated with 7 demo users (one for each role)
- Verified vendor account ready for bid submission
- Empty blockchain ready for logging

## 🚀 Deployment

### Option 1: Render.com (Recommended)

1. **Prepare for Deployment**
```bash
# Add to requirements.txt
gunicorn==21.2.0
psycopg2-binary==2.9.9
```

2. **Create Procfile**
```
web: gunicorn run:app
```

3. **Update config.py** for production database

4. **Deploy on Render**
- Connect GitHub repository
- Set environment variables
- Deploy

### Option 2: Railway.app

Similar process with Railway-specific configuration.

### Option 3: PythonAnywhere

Upload files and configure WSGI.

## 📊 Database Schema

- **users**: Authentication and roles
- **vendors**: Company profiles
- **bids**: Procurement bids with versioning
- **evaluations**: Multi-criteria scores
- **approvals**: Three-level approval records
- **blockchain_logs**: Immutable audit trail

## 🤝 Contributing

This is a hackathon project. For production use:
1. Add comprehensive unit tests
2. Implement email notifications
3. Add real-time updates (WebSockets)
4. Enhance admin panel
5. Add data export features
6. Implement advanced search/filtering

## 📄 License

MIT License - Free to use and modify

## 👨‍💻 Author

Built for Smart India Hackathon 2024

## 🙏 Acknowledgments

- Flask documentation and community
- SQLAlchemy ORM
- Modern web design principles
- Blockchain concepts for audit logging

## 📞 Support

For issues or questions:
1. Check the User Guide above
2. Review demo credentials
3. Verify installation steps
4. Check console for error messages

---

**Built with ❤️ for transparent and secure procurement**
=======
# Detrox-
>>>>>>> dc23e32d6926d374cdef3ec728898e6987c56f42
