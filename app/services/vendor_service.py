"""
Vendor Service - Vendor registration and management
"""

import hashlib
from datetime import datetime
from app import db
from app.models.vendor import Vendor
from app.models.user import User
from app.services.blockchain_service import BlockchainService
from app.models.blockchain_log import BlockchainLog

class VendorService:
    """Service for managing vendors"""
    
    @staticmethod
    def register_vendor(user_id, company_name, registration_number, address, 
                       contact_person, phone, email, documents_hash=None):
        """
        Register a new vendor
        
        Args:
            user_id: ID of the user account
            company_name: Company name
            registration_number: Business registration number
            address: Company address
            contact_person: Contact person name
            phone: Phone number
            email: Contact email
            documents_hash: Hash of uploaded documents
        
        Returns:
            Vendor: The created vendor object
        """
        try:
            # Verify user exists and is a vendor
            user = User.query.get(user_id)
            if not user:
                raise ValueError("User not found")
            
            if user.role != User.ROLE_VENDOR:
                raise ValueError("User must have VENDOR role")
            
            # Check if vendor already exists for this user
            if Vendor.query.filter_by(user_id=user_id).first():
                raise ValueError("Vendor profile already exists for this user")
            
            # Check if registration number is unique
            if Vendor.query.filter_by(registration_number=registration_number).first():
                raise ValueError("Registration number already exists")
            
            # Create vendor
            vendor = Vendor(
                user_id=user_id,
                company_name=company_name,
                registration_number=registration_number,
                address=address,
                contact_person=contact_person,
                phone=phone,
                email=email,
                documents_hash=documents_hash,
                verification_status=Vendor.STATUS_PENDING
            )
            
            db.session.add(vendor)
            db.session.flush()
            
            # Log to blockchain
            BlockchainService.create_block(
                user_id=user_id,
                action_type=BlockchainLog.ACTION_CREATE,
                entity_type=BlockchainLog.ENTITY_VENDOR,
                entity_id=vendor.id,
                data_snapshot={
                    'vendor_id': vendor.id,
                    'company_name': company_name,
                    'registration_number': registration_number,
                    'documents_hash': documents_hash,
                    'verification_status': Vendor.STATUS_PENDING,
                    'created_at': datetime.utcnow().isoformat()
                }
            )
            
            db.session.commit()
            return vendor
            
        except Exception as e:
            db.session.rollback()
            raise Exception(f"Failed to register vendor: {str(e)}")
    
    @staticmethod
    def update_vendor(vendor_id, user_id, **kwargs):
        """
        Update vendor information
        
        Args:
            vendor_id: ID of the vendor
            user_id: ID of the user making the update
            **kwargs: Fields to update
        
        Returns:
            Vendor: The updated vendor object
        """
        try:
            vendor = Vendor.query.get(vendor_id)
            if not vendor:
                raise ValueError("Vendor not found")
            
            # Update allowed fields
            allowed_fields = ['company_name', 'address', 'contact_person', 'phone', 'email']
            updated_fields = {}
            
            for field in allowed_fields:
                if field in kwargs:
                    setattr(vendor, field, kwargs[field])
                    updated_fields[field] = kwargs[field]
            
            # Log to blockchain
            BlockchainService.create_block(
                user_id=user_id,
                action_type=BlockchainLog.ACTION_UPDATE,
                entity_type=BlockchainLog.ENTITY_VENDOR,
                entity_id=vendor.id,
                data_snapshot={
                    'vendor_id': vendor.id,
                    'updated_fields': updated_fields,
                    'updated_at': datetime.utcnow().isoformat()
                }
            )
            
            db.session.commit()
            return vendor
            
        except Exception as e:
            db.session.rollback()
            raise Exception(f"Failed to update vendor: {str(e)}")
    
    @staticmethod
    def verify_vendor(vendor_id, user_id, status):
        """
        Verify or reject vendor
        
        Args:
            vendor_id: ID of the vendor
            user_id: ID of the admin/approver
            status: VERIFIED or REJECTED
        """
        try:
            vendor = Vendor.query.get(vendor_id)
            if not vendor:
                raise ValueError("Vendor not found")
            
            if status not in [Vendor.STATUS_VERIFIED, Vendor.STATUS_REJECTED]:
                raise ValueError("Invalid status")
            
            old_status = vendor.verification_status
            vendor.verification_status = status
            
            # Log to blockchain
            BlockchainService.create_block(
                user_id=user_id,
                action_type=BlockchainLog.ACTION_UPDATE,
                entity_type=BlockchainLog.ENTITY_VENDOR,
                entity_id=vendor.id,
                data_snapshot={
                    'vendor_id': vendor.id,
                    'old_status': old_status,
                    'new_status': status,
                    'verified_at': datetime.utcnow().isoformat()
                }
            )
            
            db.session.commit()
            return vendor
            
        except Exception as e:
            db.session.rollback()
            raise Exception(f"Failed to verify vendor: {str(e)}")
