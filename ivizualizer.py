# Create the IVisualizer interface that PyGWalkerVisualizer expects
@"
\"\"\"
IVisualizer Interface
Defines the contract for visualization operations.
\"\"\"

from abc import ABC, abstractmethod

class IVisualizer(ABC):
    \"\"\"Interface for visualization components\"\"\"
    
    @abstractmethod
    def render(self, data, **kwargs):
        \"\"\"Render the visualization\"\"\"
        pass
    
    @abstractmethod
    def save(self, filename: str):
        \"\"\"Save the visualization to a file\"\"\"
        pass
    
    @abstractmethod
    def display(self):
        \"\"\"Display the visualization\"\"\"
        pass
    
    @abstractmethod
    def get_config(self) -> dict:
        \"\"\"Get visualization configuration\"\"\"
        pass
"@ | Out-File -FilePath interfaces\ivisualizer.py -Encoding UTF8