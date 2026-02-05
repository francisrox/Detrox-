"""
Database initialization script with sample data for demo
"""

import os
import sys

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from app import create_app, db
from app.models import User, Vendor, Bid, Evaluation, Approval, BlockchainLog
from app.services.auth_service import AuthService
from app.services.vendor_service import VendorService

def init_database():
    """Initialize database with sample data"""
    app = create_app('development')
    
    with app.app_context():
        # Drop all tables and recreate
        print("Dropping existing tables...")
        db.drop_all()
        
        print("Creating tables...")
        db.create_all()
        
        print("Creating demo users...")
        
        # Create users for each role
        users = [
            {'username': 'vendor1', 'email': 'vendor@demo.com', 'password': 'demo123', 'role': User.ROLE_VENDOR},
            {'username': 'evaluator1', 'email': 'evaluator@demo.com', 'password': 'demo123', 'role': User.ROLE_EVALUATOR},
            {'username': 'tech_approver', 'email': 'tech@demo.com', 'password': 'demo123', 'role': User.ROLE_TECHNICAL_APPROVER},
            {'username': 'finance_approver', 'email': 'finance@demo.com', 'password': 'demo123', 'role': User.ROLE_FINANCIAL_APPROVER},
            {'username': 'security_approver', 'email': 'security@demo.com', 'password': 'demo123', 'role': User.ROLE_SECURITY_APPROVER},
            {'username': 'auditor1', 'email': 'auditor@demo.com', 'password': 'demo123', 'role': User.ROLE_AUDITOR},
            {'username': 'admin', 'email': 'admin@demo.com', 'password': 'admin123', 'role': User.ROLE_ADMIN},
        ]
        
        created_users = {}
        for user_data in users:
            try:
                user = AuthService.register_user(**user_data)
                created_users[user_data['role']] = user
                print(f"  ✓ Created {user_data['username']} ({user_data['role']})")
            except Exception as e:
                print(f"  ✗ Failed to create {user_data['username']}: {e}")
        
        # Create vendor profile for vendor user
        if User.ROLE_VENDOR in created_users:
            print("\nCreating vendor profile...")
            try:
                vendor = VendorService.register_vendor(
                    user_id=created_users[User.ROLE_VENDOR].id,
                    company_name="Demo Defense Corp",
                    registration_number="REG-2024-001",
                    address="123 Defense Street, Tech City, TC 12345",
                    contact_person="John Doe",
                    phone="+1-555-0100",
                    email="vendor@demo.com"
                )
                print(f"  ✓ Created vendor profile for {vendor.company_name}")
                
                # Verify vendor for demo purposes
                VendorService.verify_vendor(
                    vendor_id=vendor.id,
                    user_id=created_users[User.ROLE_ADMIN].id,
                    status=Vendor.STATUS_VERIFIED
                )
                print(f"  ✓ Verified vendor for demo")
            except Exception as e:
                print(f"  ✗ Failed to create vendor profile: {e}")
        
        print("\n✅ Database initialized successfully!")
        print("\n📋 Demo Credentials:")
        print("=" * 50)
        for user_data in users:
            print(f"{user_data['role']:25} | {user_data['username']:15} | {user_data['password']}")
        print("=" * 50)
        
        print("\n🌐 Start the application with: python run.py")
        print("📍 Access at: http://localhost:5000")

if __name__ == '__main__':
    init_database()
