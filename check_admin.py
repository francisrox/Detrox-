"""
Check if admin1 exists and reset password if needed
"""

from app import create_app, db
from app.models.user import User

app = create_app('development')

with app.app_context():
    print("\n" + "="*60)
    print("CHECKING USERS IN DATABASE")
    print("="*60)
    
    users = User.query.all()
    
    print(f"\nTotal users: {len(users)}\n")
    
    for user in users:
        print(f"Username: {user.username:20} | Role: {user.role}")
    
    # Check if admin1 exists
    admin = User.query.filter_by(username='admin1').first()
    
    if not admin:
        print("\n❌ admin1 NOT FOUND!")
        print("Creating admin1 user...")
        
        admin = User(
            username='admin1',
            email='admin1@demo.com',
            role=User.ROLE_ADMIN
        )
        admin.set_password('demo123')
        db.session.add(admin)
        db.session.commit()
        
        print("✅ Created admin1 with password: demo123")
    else:
        print(f"\n✅ admin1 exists (ID: {admin.id})")
        print("Resetting password to: demo123")
        admin.set_password('demo123')
        db.session.commit()
        print("✅ Password reset complete")
    
    print("\n" + "="*60)
    print("You can now login as:")
    print("  Username: admin1")
    print("  Password: demo123")
    print("="*60 + "\n")
