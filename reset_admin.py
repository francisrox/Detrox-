"""
Check what admin users exist and their passwords
"""

from app import create_app, db
from app.models.user import User

app = create_app('development')

with app.app_context():
    print("\n" + "="*60)
    print("ADMIN USERS IN DATABASE")
    print("="*60)
    
    # Find all admin users
    admins = User.query.filter_by(role=User.ROLE_ADMIN).all()
    
    if not admins:
        print("❌ No admin users found!")
    else:
        print(f"\nFound {len(admins)} admin user(s):\n")
        for admin in admins:
            print(f"Username: {admin.username}")
            print(f"Email: {admin.email}")
            print(f"ID: {admin.id}")
            print(f"Created: {admin.created_at}")
            
            # Reset password to demo123
            admin.set_password('demo123')
            print(f"✅ Password reset to: demo123")
            print("-" * 40)
        
        db.session.commit()
        print("\n✅ All admin passwords have been reset to: demo123")
    
    print("\n" + "="*60)
    print("You can now login with:")
    for admin in admins:
        print(f"  Username: {admin.username}")
    print("  Password: demo123")
    print("="*60 + "\n")
