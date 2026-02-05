"""
Blockchain Service - Core integrity layer for tamper-evident audit logging

This service implements a blockchain-style hash chain where each log entry
contains a hash of the previous entry, creating an immutable audit trail.
Any tampering with historical records breaks the chain and is immediately detected.
"""

import hashlib
import json
from datetime import datetime
from app import db
from app.models.blockchain_log import BlockchainLog

class BlockchainService:
    """Service for managing blockchain-style audit logs"""
    
    @staticmethod
    def _calculate_hash(data_snapshot, previous_hash, timestamp, user_id):
        """
        Calculate SHA-256 hash for a block
        
        Hash Formula: SHA256(data_snapshot + previous_hash + timestamp + user_id)
        """
        # Create a deterministic string representation
        hash_input = {
            'data': data_snapshot,
            'previous_hash': previous_hash or '',
            'timestamp': timestamp.isoformat(),
            'user_id': user_id
        }
        
        # Convert to JSON string (sorted keys for consistency)
        hash_string = json.dumps(hash_input, sort_keys=True)
        
        # Calculate SHA-256 hash
        return hashlib.sha256(hash_string.encode()).hexdigest()
    
    @staticmethod
    def create_block(user_id, action_type, entity_type, entity_id, data_snapshot):
        """
        Create a new blockchain log entry
        
        Args:
            user_id: ID of user performing the action
            action_type: Type of action (CREATE, UPDATE, DELETE, etc.)
            entity_type: Type of entity (BID, VENDOR, etc.)
            entity_id: ID of the entity
            data_snapshot: Dictionary containing snapshot of data
        
        Returns:
            BlockchainLog: The created blockchain log entry
        """
        try:
            # Get the last block to chain from
            last_block = BlockchainLog.query.order_by(BlockchainLog.block_index.desc()).first()
            
            # Determine block index and previous hash
            if last_block:
                block_index = last_block.block_index + 1
                previous_hash = last_block.current_hash
            else:
                # Genesis block
                block_index = 0
                previous_hash = None
            
            # Create timestamp
            timestamp = datetime.utcnow()
            
            # Calculate current hash
            current_hash = BlockchainService._calculate_hash(
                data_snapshot, 
                previous_hash, 
                timestamp, 
                user_id
            )
            
            # Create blockchain log entry
            block = BlockchainLog(
                block_index=block_index,
                timestamp=timestamp,
                user_id=user_id,
                action_type=action_type,
                entity_type=entity_type,
                entity_id=entity_id,
                data_snapshot=data_snapshot,
                previous_hash=previous_hash,
                current_hash=current_hash
            )
            
            db.session.add(block)
            db.session.commit()
            
            return block
            
        except Exception as e:
            db.session.rollback()
            raise Exception(f"Failed to create blockchain block: {str(e)}")
    
    @staticmethod
    def verify_chain():
        """
        Verify the integrity of the entire blockchain
        
        Returns:
            dict: {
                'valid': bool,
                'total_blocks': int,
                'tampered_block': int or None,
                'message': str
            }
        """
        blocks = BlockchainLog.query.order_by(BlockchainLog.block_index).all()
        
        if not blocks:
            return {
                'valid': True,
                'total_blocks': 0,
                'tampered_block': None,
                'message': 'No blocks in chain'
            }
        
        # Verify each block
        for i, block in enumerate(blocks):
            # Check block index continuity
            if block.block_index != i:
                return {
                    'valid': False,
                    'total_blocks': len(blocks),
                    'tampered_block': block.block_index,
                    'message': f'Block index mismatch at block {block.block_index}'
                }
            
            # Verify hash
            expected_hash = BlockchainService._calculate_hash(
                block.data_snapshot,
                block.previous_hash,
                block.timestamp,
                block.user_id
            )
            
            if block.current_hash != expected_hash:
                return {
                    'valid': False,
                    'total_blocks': len(blocks),
                    'tampered_block': block.block_index,
                    'message': f'Hash mismatch at block {block.block_index} - data has been tampered'
                }
            
            # Verify chain linkage (except for genesis block)
            if i > 0:
                previous_block = blocks[i - 1]
                if block.previous_hash != previous_block.current_hash:
                    return {
                        'valid': False,
                        'total_blocks': len(blocks),
                        'tampered_block': block.block_index,
                        'message': f'Chain broken at block {block.block_index}'
                    }
        
        return {
            'valid': True,
            'total_blocks': len(blocks),
            'tampered_block': None,
            'message': 'Blockchain integrity verified - all blocks valid'
        }
    
    @staticmethod
    def detect_tampering(block_id):
        """
        Check if a specific block has been tampered with
        
        Args:
            block_id: ID of the block to check
        
        Returns:
            dict: {'tampered': bool, 'message': str}
        """
        block = BlockchainLog.query.get(block_id)
        
        if not block:
            return {'tampered': False, 'message': 'Block not found'}
        
        # Recalculate hash
        expected_hash = BlockchainService._calculate_hash(
            block.data_snapshot,
            block.previous_hash,
            block.timestamp,
            block.user_id
        )
        
        if block.current_hash != expected_hash:
            return {
                'tampered': True,
                'message': f'Block {block.block_index} has been tampered - hash mismatch'
            }
        
        return {
            'tampered': False,
            'message': f'Block {block.block_index} is valid'
        }
    
    @staticmethod
    def get_entity_history(entity_type, entity_id):
        """
        Get complete blockchain history for a specific entity
        
        Args:
            entity_type: Type of entity (BID, VENDOR, etc.)
            entity_id: ID of the entity
        
        Returns:
            list: List of blockchain log entries
        """
        return BlockchainLog.query.filter_by(
            entity_type=entity_type,
            entity_id=entity_id
        ).order_by(BlockchainLog.timestamp).all()
    
    @staticmethod
    def get_user_activity(user_id, limit=50):
        """
        Get recent activity for a specific user
        
        Args:
            user_id: ID of the user
            limit: Maximum number of records to return
        
        Returns:
            list: List of blockchain log entries
        """
        return BlockchainLog.query.filter_by(
            user_id=user_id
        ).order_by(BlockchainLog.timestamp.desc()).limit(limit).all()
    
    @staticmethod
    def get_timeline(limit=100):
        """
        Get recent activity timeline across all entities
        
        Args:
            limit: Maximum number of records to return
        
        Returns:
            list: List of blockchain log entries
        """
        return BlockchainLog.query.order_by(
            BlockchainLog.timestamp.desc()
        ).limit(limit).all()
