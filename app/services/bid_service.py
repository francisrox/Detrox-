"""
Bid Service - Bid submission, versioning, and lifecycle management
"""

import os
import hashlib
from datetime import datetime
from werkzeug.utils import secure_filename
from app import db
from app.models.bid import Bid
from app.models.vendor import Vendor
from app.services.blockchain_service import BlockchainService
from app.models.blockchain_log import BlockchainLog

class BidService:
    """Service for managing bids"""
    
    @staticmethod
    def _calculate_file_hash(file_path):
        """Calculate SHA-256 hash of a file"""
        sha256_hash = hashlib.sha256()
        with open(file_path, "rb") as f:
            for byte_block in iter(lambda: f.read(4096), b""):
                sha256_hash.update(byte_block)
        return sha256_hash.hexdigest()
    
    @staticmethod
    def create_bid(vendor_id, title, description, price, document_file=None, upload_folder='uploads'):
        """
        Create a new bid
        
        Args:
            vendor_id: ID of the vendor
            title: Bid title
            description: Bid description
            price: Bid price
            document_file: Uploaded file object (optional)
            upload_folder: Directory to store uploaded files
        
        Returns:
            Bid: The created bid object
        """
        try:
            # Verify vendor exists
            vendor = Vendor.query.get(vendor_id)
            if not vendor:
                raise ValueError("Vendor not found")
            
            # Handle file upload
            document_path = None
            document_hash = None
            
            if document_file:
                # Secure filename
                filename = secure_filename(document_file.filename)
                timestamp = datetime.utcnow().strftime('%Y%m%d_%H%M%S')
                filename = f"{vendor_id}_{timestamp}_{filename}"
                
                # Save file
                if not os.path.exists(upload_folder):
                    os.makedirs(upload_folder)
                
                file_path = os.path.join(upload_folder, filename)
                document_file.save(file_path)
                
                # Calculate hash
                document_hash = BidService._calculate_file_hash(file_path)
                document_path = file_path
            
            # Create bid
            bid = Bid(
                vendor_id=vendor_id,
                title=title,
                description=description,
                price=price,
                document_path=document_path,
                document_hash=document_hash,
                version=1,
                status=Bid.STATUS_DRAFT
            )
            
            db.session.add(bid)
            db.session.flush()
            
            # Log to blockchain
            BlockchainService.create_block(
                user_id=vendor.user_id,
                action_type=BlockchainLog.ACTION_CREATE,
                entity_type=BlockchainLog.ENTITY_BID,
                entity_id=bid.id,
                data_snapshot={
                    'bid_id': bid.id,
                    'vendor_id': vendor_id,
                    'title': title,
                    'price': price,
                    'document_hash': document_hash,
                    'version': 1,
                    'status': Bid.STATUS_DRAFT,
                    'created_at': datetime.utcnow().isoformat()
                }
            )
            
            db.session.commit()
            return bid
            
        except Exception as e:
            db.session.rollback()
            raise Exception(f"Failed to create bid: {str(e)}")
    
    @staticmethod
    def submit_bid(bid_id, user_id):
        """
        Submit a draft bid
        
        Args:
            bid_id: ID of the bid
            user_id: ID of the user submitting
        
        Returns:
            Bid: The updated bid object
        """
        try:
            bid = Bid.query.get(bid_id)
            if not bid:
                raise ValueError("Bid not found")
            
            if bid.status != Bid.STATUS_DRAFT:
                raise ValueError("Only draft bids can be submitted")
            
            # Update status
            bid.status = Bid.STATUS_SUBMITTED
            bid.submitted_at = datetime.utcnow()
            
            # Log to blockchain
            BlockchainService.create_block(
                user_id=user_id,
                action_type=BlockchainLog.ACTION_SUBMIT,
                entity_type=BlockchainLog.ENTITY_BID,
                entity_id=bid.id,
                data_snapshot={
                    'bid_id': bid.id,
                    'title': bid.title,
                    'status': Bid.STATUS_SUBMITTED,
                    'submitted_at': bid.submitted_at.isoformat()
                }
            )
            
            db.session.commit()
            return bid
            
        except Exception as e:
            db.session.rollback()
            raise Exception(f"Failed to submit bid: {str(e)}")
    
    @staticmethod
    def update_bid(bid_id, user_id, title=None, description=None, price=None, document_file=None, upload_folder='uploads'):
        """
        Update a bid (creates a new version)
        
        Args:
            bid_id: ID of the original bid
            user_id: ID of the user updating
            title: New title (optional)
            description: New description (optional)
            price: New price (optional)
            document_file: New document file (optional)
            upload_folder: Directory to store uploaded files
        
        Returns:
            Bid: The new version bid object
        """
        try:
            original_bid = Bid.query.get(bid_id)
            if not original_bid:
                raise ValueError("Bid not found")
            
            if original_bid.status == Bid.STATUS_LOCKED:
                raise ValueError("Cannot update locked bid")
            
            # Handle file upload
            document_path = original_bid.document_path
            document_hash = original_bid.document_hash
            
            if document_file:
                vendor_id = original_bid.vendor_id
                filename = secure_filename(document_file.filename)
                timestamp = datetime.utcnow().strftime('%Y%m%d_%H%M%S')
                filename = f"{vendor_id}_{timestamp}_{filename}"
                
                if not os.path.exists(upload_folder):
                    os.makedirs(upload_folder)
                
                file_path = os.path.join(upload_folder, filename)
                document_file.save(file_path)
                
                document_hash = BidService._calculate_file_hash(file_path)
                document_path = file_path
            
            # Create new version
            new_version = Bid(
                vendor_id=original_bid.vendor_id,
                title=title or original_bid.title,
                description=description or original_bid.description,
                price=price or original_bid.price,
                document_path=document_path,
                document_hash=document_hash,
                version=original_bid.version + 1,
                parent_bid_id=original_bid.id,
                status=Bid.STATUS_DRAFT,
                deadline=original_bid.deadline
            )
            
            db.session.add(new_version)
            db.session.flush()
            
            # Log to blockchain
            BlockchainService.create_block(
                user_id=user_id,
                action_type=BlockchainLog.ACTION_UPDATE,
                entity_type=BlockchainLog.ENTITY_BID,
                entity_id=new_version.id,
                data_snapshot={
                    'bid_id': new_version.id,
                    'parent_bid_id': original_bid.id,
                    'version': new_version.version,
                    'title': new_version.title,
                    'price': new_version.price,
                    'document_hash': document_hash,
                    'updated_at': datetime.utcnow().isoformat()
                }
            )
            
            db.session.commit()
            return new_version
            
        except Exception as e:
            db.session.rollback()
            raise Exception(f"Failed to update bid: {str(e)}")
    
    @staticmethod
    def get_bid_versions(bid_id):
        """Get all versions of a bid"""
        bid = Bid.query.get(bid_id)
        if not bid:
            return []
        
        # Find root bid
        root_bid = bid
        while root_bid.parent_bid_id:
            root_bid = Bid.query.get(root_bid.parent_bid_id)
        
        # Get all versions
        versions = [root_bid]
        versions.extend(root_bid.versions.all())
        
        return sorted(versions, key=lambda x: x.version)
    
    @staticmethod
    def change_status(bid_id, new_status, user_id):
        """
        Change bid status
        
        Args:
            bid_id: ID of the bid
            new_status: New status
            user_id: ID of the user making the change
        """
        try:
            bid = Bid.query.get(bid_id)
            if not bid:
                raise ValueError("Bid not found")
            
            old_status = bid.status
            bid.status = new_status
            
            # Log to blockchain
            BlockchainService.create_block(
                user_id=user_id,
                action_type=BlockchainLog.ACTION_UPDATE,
                entity_type=BlockchainLog.ENTITY_BID,
                entity_id=bid.id,
                data_snapshot={
                    'bid_id': bid.id,
                    'old_status': old_status,
                    'new_status': new_status,
                    'changed_at': datetime.utcnow().isoformat()
                }
            )
            
            db.session.commit()
            return bid
            
        except Exception as e:
            db.session.rollback()
            raise Exception(f"Failed to change bid status: {str(e)}")
