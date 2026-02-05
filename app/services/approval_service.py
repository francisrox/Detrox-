"""
Approval Service - Multi-level approval workflow
"""

import hashlib
from datetime import datetime
from app import db
from app.models.approval import Approval
from app.models.bid import Bid
from app.models.user import User
from app.services.blockchain_service import BlockchainService
from app.services.bid_service import BidService
from app.models.blockchain_log import BlockchainLog

class ApprovalService:
    """Service for managing multi-level approval workflow"""
    
    # Define approval order
    APPROVAL_ORDER = [
        Approval.TYPE_TECHNICAL,
        Approval.TYPE_FINANCIAL,
        Approval.TYPE_SECURITY
    ]
    
    # Map approval types to required roles
    APPROVAL_ROLES = {
        Approval.TYPE_TECHNICAL: User.ROLE_TECHNICAL_APPROVER,
        Approval.TYPE_FINANCIAL: User.ROLE_FINANCIAL_APPROVER,
        Approval.TYPE_SECURITY: User.ROLE_SECURITY_APPROVER
    }
    
    @staticmethod
    def _generate_signature_hash(approval_type, bid_id, approver_id, status):
        """Generate simulated digital signature"""
        signature_data = f"{approval_type}:{bid_id}:{approver_id}:{status}:{datetime.utcnow().isoformat()}"
        return hashlib.sha256(signature_data.encode()).hexdigest()
    
    @staticmethod
    def create_approval(bid_id, approver_id, approval_type, status, comments=None):
        """
        Create an approval decision
        
        Args:
            bid_id: ID of the bid
            approver_id: ID of the approver
            approval_type: Type of approval (TECHNICAL, FINANCIAL, SECURITY)
            status: APPROVED or REJECTED
            comments: Optional comments
        
        Returns:
            Approval: The created approval object
        """
        try:
            # Verify bid exists
            bid = Bid.query.get(bid_id)
            if not bid:
                raise ValueError("Bid not found")
            
            # Verify approver exists and has correct role
            approver = User.query.get(approver_id)
            if not approver:
                raise ValueError("Approver not found")
            
            required_role = ApprovalService.APPROVAL_ROLES.get(approval_type)
            if approver.role != required_role:
                raise ValueError(f"User must have {required_role} role for {approval_type} approval")
            
            # Check if approval already exists
            existing = Approval.query.filter_by(
                bid_id=bid_id,
                approval_type=approval_type
            ).first()
            
            if existing:
                raise ValueError(f"{approval_type} approval already exists for this bid")
            
            # Verify approval order
            if not ApprovalService._check_approval_order(bid_id, approval_type):
                raise ValueError(f"Previous approvals must be completed before {approval_type} approval")
            
            # Validate status
            if status not in [Approval.STATUS_APPROVED, Approval.STATUS_REJECTED]:
                raise ValueError("Status must be APPROVED or REJECTED")
            
            # Generate signature hash
            signature_hash = ApprovalService._generate_signature_hash(
                approval_type, bid_id, approver_id, status
            )
            
            # Create approval
            approval = Approval(
                bid_id=bid_id,
                approver_id=approver_id,
                approval_type=approval_type,
                status=status,
                comments=comments,
                signature_hash=signature_hash
            )
            
            db.session.add(approval)
            db.session.flush()
            
            # Update bid status based on approval
            ApprovalService._update_bid_status(bid, approval_type, status, approver_id)
            
            # Log to blockchain
            BlockchainService.create_block(
                user_id=approver_id,
                action_type=BlockchainLog.ACTION_APPROVE if status == Approval.STATUS_APPROVED else BlockchainLog.ACTION_REJECT,
                entity_type=BlockchainLog.ENTITY_APPROVAL,
                entity_id=approval.id,
                data_snapshot={
                    'approval_id': approval.id,
                    'bid_id': bid_id,
                    'approver_id': approver_id,
                    'approval_type': approval_type,
                    'status': status,
                    'signature_hash': signature_hash,
                    'approved_at': datetime.utcnow().isoformat()
                }
            )
            
            db.session.commit()
            return approval
            
        except Exception as e:
            db.session.rollback()
            raise Exception(f"Failed to create approval: {str(e)}")
    
    @staticmethod
    def _check_approval_order(bid_id, approval_type):
        """
        Check if previous approvals are completed
        
        Args:
            bid_id: ID of the bid
            approval_type: Type of approval being requested
        
        Returns:
            bool: True if order is correct, False otherwise
        """
        # Get index of current approval type
        try:
            current_index = ApprovalService.APPROVAL_ORDER.index(approval_type)
        except ValueError:
            return False
        
        # Check all previous approvals exist and are approved
        for i in range(current_index):
            previous_type = ApprovalService.APPROVAL_ORDER[i]
            previous_approval = Approval.query.filter_by(
                bid_id=bid_id,
                approval_type=previous_type,
                status=Approval.STATUS_APPROVED
            ).first()
            
            if not previous_approval:
                return False
        
        return True
    
    @staticmethod
    def _update_bid_status(bid, approval_type, status, user_id):
        """Update bid status based on approval"""
        if status == Approval.STATUS_REJECTED:
            BidService.change_status(bid.id, Bid.STATUS_REJECTED, user_id)
        elif status == Approval.STATUS_APPROVED:
            # Move to next approval stage or mark as approved
            if approval_type == Approval.TYPE_TECHNICAL:
                BidService.change_status(bid.id, Bid.STATUS_PENDING_FINANCIAL, user_id)
            elif approval_type == Approval.TYPE_FINANCIAL:
                BidService.change_status(bid.id, Bid.STATUS_PENDING_SECURITY, user_id)
            elif approval_type == Approval.TYPE_SECURITY:
                # All approvals complete - lock the bid
                BidService.change_status(bid.id, Bid.STATUS_LOCKED, user_id)
    
    @staticmethod
    def get_pending_approvals(approver_id):
        """
        Get pending approvals for a specific approver
        
        Args:
            approver_id: ID of the approver
        
        Returns:
            list: List of bids pending approval
        """
        approver = User.query.get(approver_id)
        if not approver:
            return []
        
        # Determine approval type based on role
        approval_type = None
        for atype, role in ApprovalService.APPROVAL_ROLES.items():
            if approver.role == role:
                approval_type = atype
                break
        
        if not approval_type:
            return []
        
        # Get bids that need this approval type
        # and don't already have it
        approved_bid_ids = db.session.query(Approval.bid_id).filter_by(
            approval_type=approval_type
        ).all()
        approved_bid_ids = [bid_id[0] for bid_id in approved_bid_ids]
        
        # Get appropriate bid status
        if approval_type == Approval.TYPE_TECHNICAL:
            status = Bid.STATUS_PENDING_TECHNICAL
        elif approval_type == Approval.TYPE_FINANCIAL:
            status = Bid.STATUS_PENDING_FINANCIAL
        else:  # SECURITY
            status = Bid.STATUS_PENDING_SECURITY
        
        # Get bids with correct status that haven't been approved yet
        pending_bids = Bid.query.filter(
            Bid.status == status,
            ~Bid.id.in_(approved_bid_ids)
        ).all()
        
        return pending_bids
    
    @staticmethod
    def get_bid_approvals(bid_id):
        """Get all approvals for a bid"""
        return Approval.query.filter_by(bid_id=bid_id).order_by(Approval.approved_at).all()
