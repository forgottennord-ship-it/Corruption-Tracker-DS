"""IMLEngine Interface - Defines the contract for machine learning operations."""

from abc import ABC, abstractmethod

class IMLEngine(ABC):
    """Interface for ML operations"""
    
    @abstractmethod
    def train(self, data, labels):
        """Train a model on the provided data"""
        pass
    
    @abstractmethod
    def predict(self, data):
        """Make predictions on new data"""
        pass
    
    @abstractmethod
    def evaluate(self, test_data, test_labels) -> dict:
        """Evaluate model performance"""
        pass
