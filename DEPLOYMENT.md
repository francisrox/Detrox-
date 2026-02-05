# Deployment Guide - Secure Defense Procurement Platform

## 🚀 Quick Deployment Options

### Option 1: Render.com (Recommended - Free Tier Available)

#### Prerequisites
- GitHub account
- Render.com account (free)

#### Steps

1. **Push Code to GitHub**
```bash
cd secure_procurement
git init
git add .
git commit -m "Initial commit - Secure Procurement Platform"
git remote add origin <your-github-repo-url>
git push -u origin main
```

2. **Create New Web Service on Render**
- Go to https://render.com
- Click "New +" → "Web Service"
- Connect your GitHub repository
- Configure:
  - **Name**: `secure-procurement`
  - **Environment**: `Python 3`
  - **Build Command**: `pip install -r requirements.txt`
  - **Start Command**: `gunicorn run:app`

3. **Set Environment Variables**
```
SECRET_KEY=your-super-secret-key-change-this
DATABASE_URL=postgresql://user:pass@host/dbname
FLASK_ENV=production
UPLOAD_FOLDER=./uploads
MAX_FILE_SIZE=10485760
```

4. **Deploy**
- Click "Create Web Service"
- Wait for deployment (5-10 minutes)
- Access your app at: `https://secure-procurement.onrender.com`

5. **Initialize Database**
```bash
# SSH into Render instance or use Render Shell
python init_db.py
```

---

### Option 2: Railway.app

#### Steps

1. **Install Railway CLI**
```bash
npm install -g @railway/cli
```

2. **Login and Initialize**
```bash
railway login
railway init
```

3. **Add PostgreSQL Database**
```bash
railway add postgresql
```

4. **Deploy**
```bash
railway up
```

5. **Set Environment Variables**
```bash
railway variables set SECRET_KEY=your-secret-key
railway variables set FLASK_ENV=production
```

6. **Initialize Database**
```bash
railway run python init_db.py
```

---

### Option 3: PythonAnywhere

#### Steps

1. **Create Account** at https://www.pythonanywhere.com

2. **Upload Files**
- Use "Files" tab to upload project
- Or clone from GitHub

3. **Create Virtual Environment**
```bash
mkvirtualenv --python=/usr/bin/python3.10 procurement-env
pip install -r requirements.txt
```

4. **Configure WSGI**
Edit `/var/www/yourusername_pythonanywhere_com_wsgi.py`:
```python
import sys
path = '/home/yourusername/secure_procurement'
if path not in sys.path:
    sys.path.append(path)

from run import app as application
```

5. **Initialize Database**
```bash
python init_db.py
```

6. **Reload Web App**
- Click "Reload" button in Web tab

---

## 🗄️ Database Configuration

### SQLite (Development)
Already configured in `.env`:
```
DATABASE_URL=sqlite:///procurement.db
```

### PostgreSQL (Production)

1. **Get Database URL** from your hosting provider

2. **Update .env**
```
DATABASE_URL=postgresql://username:password@host:port/database
```

3. **Install psycopg2**
Already in requirements.txt:
```
psycopg2-binary==2.9.9
```

---

## 🔐 Security Checklist

### Before Deployment

- [ ] Change `SECRET_KEY` in `.env` to a strong random value
- [ ] Set `FLASK_ENV=production`
- [ ] Review and update allowed file types
- [ ] Configure HTTPS/SSL (most platforms do this automatically)
- [ ] Set up database backups
- [ ] Review CORS settings if needed
- [ ] Disable debug mode

### Generate Strong SECRET_KEY
```python
import secrets
print(secrets.token_hex(32))
```

---

## 📊 Post-Deployment Steps

### 1. Initialize Database
```bash
python init_db.py
```

This creates:
- All database tables
- 7 demo users (one for each role)
- Verified vendor account
- Genesis blockchain block

### 2. Test Demo Credentials

| Role | Username | Password |
|------|----------|----------|
| Vendor | vendor1 | demo123 |
| Evaluator | evaluator1 | demo123 |
| Technical Approver | tech_approver | demo123 |
| Financial Approver | finance_approver | demo123 |
| Security Approver | security_approver | demo123 |
| Auditor | auditor1 | demo123 |
| Admin | admin1 | demo123 |

### 3. Verify Features

- [ ] Login with each role
- [ ] Create a bid (as vendor)
- [ ] Evaluate bid (as evaluator)
- [ ] Approve bid (as approvers)
- [ ] View audit logs (as auditor)
- [ ] Check admin dashboard (as admin)

### 4. Change Demo Passwords

For production use, change all demo passwords:
```python
from app.models.user import User
from app import db, create_app

app = create_app()
with app.app_context():
    user = User.query.filter_by(username='vendor1').first()
    user.set_password('new-secure-password')
    db.session.commit()
```

---

## 🔧 Troubleshooting

### Common Issues

**1. Database Connection Error**
- Verify DATABASE_URL is correct
- Check database service is running
- Ensure psycopg2-binary is installed

**2. Static Files Not Loading**
- Configure static file serving
- Use CDN for production
- Check file permissions

**3. File Upload Errors**
- Verify UPLOAD_FOLDER exists
- Check write permissions
- Ensure MAX_FILE_SIZE is set

**4. CSRF Token Errors**
- Verify SECRET_KEY is set
- Check session configuration
- Clear browser cookies

---

## 📈 Monitoring & Maintenance

### Health Check Endpoint
```
GET /health
```
Returns: `{"status": "healthy"}`

### Blockchain Integrity Check
```
GET /admin/system-health
```
Verifies blockchain integrity

### Database Backup
```bash
# PostgreSQL
pg_dump dbname > backup.sql

# SQLite
cp procurement.db procurement_backup.db
```

---

## 🎯 Production Recommendations

### Performance
- Use gunicorn with multiple workers
- Enable gzip compression
- Implement caching (Redis)
- Use CDN for static files

### Security
- Enable HTTPS (SSL/TLS)
- Set up firewall rules
- Implement rate limiting
- Regular security audits

### Monitoring
- Set up error tracking (Sentry)
- Monitor server metrics
- Log aggregation
- Uptime monitoring

---

## 📞 Support

### Logs Location
- Application logs: Check hosting platform dashboard
- Error logs: stderr output
- Access logs: Platform-specific

### Common Commands
```bash
# View logs (Render)
render logs

# View logs (Railway)
railway logs

# Restart app
# Use platform dashboard or CLI
```

---

## ✅ Deployment Checklist

- [ ] Code pushed to GitHub
- [ ] Environment variables configured
- [ ] Database provisioned
- [ ] Application deployed
- [ ] Database initialized
- [ ] Demo credentials tested
- [ ] All features verified
- [ ] HTTPS enabled
- [ ] Monitoring set up
- [ ] Backup configured

---

**🎉 Your Secure Procurement Platform is now live!**

Access at: `https://your-app-url.com`
