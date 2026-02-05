"""
Application entry point
"""

import os
from app import create_app, db
from app.models import User, Vendor, Bid, Evaluation, Approval, BlockchainLog, ProductLifecycle

# Create application
app = create_app(os.getenv('FLASK_ENV', 'development'))

# Shell context for flask shell
@app.shell_context_processor
def make_shell_context():
    return {
        'db': db,
        'User': User,
        'Vendor': Vendor,
        'Bid': Bid,
        'Evaluation': Evaluation,
        'Approval': Approval,
        'BlockchainLog': BlockchainLog,
        'ProductLifecycle': ProductLifecycle
    }

if __name__ == '__main__':
    with app.app_context():
        # Create tables if they don't exist
        db.create_all()
        print("Database tables created successfully!")
    
    # Run application
    app.run(debug=True, host='0.0.0.0', port=5000)
