"""
Evaluation Service - Bid evaluation and scoring
"""

from datetime import datetime
from app import db
from app.models.evaluation import Evaluation
from app.models.bid import Bid
from app.models.user import User
from app.services.blockchain_service import BlockchainService
from app.models.blockchain_log import BlockchainLog

class EvaluationService:
    """Service for managing bid evaluations"""
    
    @staticmethod
    def create_evaluation(bid_id, evaluator_id, score, comments=None, criteria=None):
        """
        Create a new evaluation
        
        Args:
            bid_id: ID of the bid
            evaluator_id: ID of the evaluator
            score: Evaluation score
            comments: Optional comments
            criteria: Optional evaluation criteria (dict)
        
        Returns:
            Evaluation: The created evaluation object
        """
        try:
            # Verify bid exists
            bid = Bid.query.get(bid_id)
            if not bid:
                raise ValueError("Bid not found")
            
            # Verify evaluator exists and has correct role
            evaluator = User.query.get(evaluator_id)
            if not evaluator or evaluator.role != User.ROLE_EVALUATOR:
                raise ValueError("Invalid evaluator")
            
            # Check if evaluation already exists
            existing = Evaluation.query.filter_by(
                bid_id=bid_id,
                evaluator_id=evaluator_id
            ).first()
            
            if existing:
                raise ValueError("Evaluation already exists for this bid and evaluator")
            
            # Validate score
            if not (0 <= score <= 100):
                raise ValueError("Score must be between 0 and 100")
            
            # Create evaluation
            evaluation = Evaluation(
                bid_id=bid_id,
                evaluator_id=evaluator_id,
                score=score,
                comments=comments,
                criteria=criteria,
                is_locked=False
            )
            
            db.session.add(evaluation)
            db.session.flush()
            
            # Log to blockchain
            BlockchainService.create_block(
                user_id=evaluator_id,
                action_type=BlockchainLog.ACTION_EVALUATE,
                entity_type=BlockchainLog.ENTITY_EVALUATION,
                entity_id=evaluation.id,
                data_snapshot={
                    'evaluation_id': evaluation.id,
                    'bid_id': bid_id,
                    'evaluator_id': evaluator_id,
                    'score': score,
                    'criteria': criteria,
                    'evaluated_at': datetime.utcnow().isoformat()
                }
            )
            
            db.session.commit()
            return evaluation
            
        except Exception as e:
            db.session.rollback()
            raise Exception(f"Failed to create evaluation: {str(e)}")
    
    @staticmethod
    def update_evaluation(evaluation_id, evaluator_id, score=None, comments=None, criteria=None):
        """
        Update an evaluation (only if not locked)
        
        Args:
            evaluation_id: ID of the evaluation
            evaluator_id: ID of the evaluator
            score: New score (optional)
            comments: New comments (optional)
            criteria: New criteria (optional)
        
        Returns:
            Evaluation: The updated evaluation object
        """
        try:
            evaluation = Evaluation.query.get(evaluation_id)
            if not evaluation:
                raise ValueError("Evaluation not found")
            
            if evaluation.is_locked:
                raise ValueError("Cannot update locked evaluation")
            
            if evaluation.evaluator_id != evaluator_id:
                raise ValueError("Only the original evaluator can update this evaluation")
            
            # Update fields
            if score is not None:
                if not (0 <= score <= 100):
                    raise ValueError("Score must be between 0 and 100")
                evaluation.score = score
            
            if comments is not None:
                evaluation.comments = comments
            
            if criteria is not None:
                evaluation.criteria = criteria
            
            # Log to blockchain
            BlockchainService.create_block(
                user_id=evaluator_id,
                action_type=BlockchainLog.ACTION_UPDATE,
                entity_type=BlockchainLog.ENTITY_EVALUATION,
                entity_id=evaluation.id,
                data_snapshot={
                    'evaluation_id': evaluation.id,
                    'bid_id': evaluation.bid_id,
                    'score': evaluation.score,
                    'updated_at': datetime.utcnow().isoformat()
                }
            )
            
            db.session.commit()
            return evaluation
            
        except Exception as e:
            db.session.rollback()
            raise Exception(f"Failed to update evaluation: {str(e)}")
    
    @staticmethod
    def lock_evaluation(evaluation_id, evaluator_id):
        """
        Lock an evaluation (makes it immutable)
        
        Args:
            evaluation_id: ID of the evaluation
            evaluator_id: ID of the evaluator
        """
        try:
            evaluation = Evaluation.query.get(evaluation_id)
            if not evaluation:
                raise ValueError("Evaluation not found")
            
            if evaluation.evaluator_id != evaluator_id:
                raise ValueError("Only the original evaluator can lock this evaluation")
            
            evaluation.is_locked = True
            
            # Update bid status to trigger approval workflow
            bid = Bid.query.get(evaluation.bid_id)
            if bid and bid.status in [Bid.STATUS_SUBMITTED, Bid.STATUS_UNDER_EVALUATION]:
                # Change to PENDING_TECHNICAL to start approval workflow
                from app.services.bid_service import BidService
                BidService.change_status(bid.id, Bid.STATUS_PENDING_TECHNICAL, evaluator_id)
            
            # Log to blockchain
            BlockchainService.create_block(
                user_id=evaluator_id,
                action_type=BlockchainLog.ACTION_UPDATE,
                entity_type=BlockchainLog.ENTITY_EVALUATION,
                entity_id=evaluation.id,
                data_snapshot={
                    'evaluation_id': evaluation.id,
                    'action': 'locked',
                    'locked_at': datetime.utcnow().isoformat()
                }
            )
            
            db.session.commit()
            return evaluation
            
        except Exception as e:
            db.session.rollback()
            raise Exception(f"Failed to lock evaluation: {str(e)}")
    
    @staticmethod
    def get_bid_evaluations(bid_id):
        """Get all evaluations for a bid"""
        return Evaluation.query.filter_by(bid_id=bid_id).all()
    
    @staticmethod
    def get_average_score(bid_id):
        """Calculate average score for a bid"""
        evaluations = Evaluation.query.filter_by(bid_id=bid_id).all()
        if not evaluations:
            return None
        
        total_score = sum(e.score for e in evaluations)
        return total_score / len(evaluations)
