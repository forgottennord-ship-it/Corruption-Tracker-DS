"""IDetector Interface - Defines the contract for corruption detection algorithms."""

from abc import ABC, abstractmethod

class IDetector(ABC):
    """Interface for corruption detection"""
    
    @abstractmethod
    def analyze(self, data) -> dict:
        """Analyze data for corruption indicators"""
        pass
    
    @abstractmethod
    def get_detection_rules(self) -> list:
        """Get the list of detection rules used"""
        pass
