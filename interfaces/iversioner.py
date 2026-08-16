"""IVersioner Interface - Defines the contract for version control operations."""

from abc import ABC, abstractmethod

class IVersioner(ABC):
    """Interface for version control operations"""
    
    @abstractmethod
    def get_version(self) -> str:
        """Get the current version of the system"""
        pass
    
    @abstractmethod
    def save_snapshot(self, data: dict, description: str) -> str:
        """Save a snapshot of the current state"""
        pass
    
    @abstractmethod
    def get_snapshot(self, snapshot_id: str) -> dict:
        """Retrieve a previously saved snapshot"""
        pass
    
    @abstractmethod
    def list_snapshots(self) -> list:
        """List all available snapshots"""
        pass
