import uuid
from dataclasses import dataclass, field
from typing import List, Optional

@dataclass
class ShapeModel:
    """
    Represents a single node in the diagram.
    """
    x: int
    y: int
    width: int = 100
    height: int = 50
    shape_type: str = "rectangle"  # 'rectangle' or 'ellipse'
    color: str = "#e1e1e1"
    text: str = "Node"
    id: str = field(default_factory=lambda: str(uuid.uuid4()))

class DiagramModel:
    """
    Manages the collection of all shapes and connections.
    Acts as the 'Source of Truth' for the application.
    """
    def __init__(self):
        self.shapes: List[ShapeModel] = []
        self.selected_shape_id: Optional[str] = None

    def add_shape(self, shape: ShapeModel) -> None:
        self.shapes.append(shape)

    def get_shape_by_id(self, shape_id: str) -> Optional[ShapeModel]:
        return next((s for s in self.shapes if s.id == shape_id), None)
    
    def move_shape(self, shape_id: str, dx: int, dy: int) -> None:
        shape = self.get_shape_by_id(shape_id)
        if shape:
            shape.x += dx
            shape.y += dy