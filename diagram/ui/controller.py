import tkinter as tk
from core.model import ShapeModel, DiagramModel
from ui.view import DiagramView

class DiagramController:
    """
    Connects User Input (View) -> Business Logic (Model) -> Updates UI (View)
    """
    def __init__(self, model: DiagramModel, view: DiagramView):
        self.model = model
        self.view = view
        
        # Interaction State
        self.drag_data = {"x": 0, "y": 0, "item": None}

        self._bind_events()

    def _bind_events(self):
        # Toolbar Commands
        self.view.btn_rect.config(command=lambda: self.add_shape("rectangle"))
        self.view.btn_circle.config(command=lambda: self.add_shape("ellipse"))

        # Canvas Mouse Events
        self.view.canvas.bind("<Button-1>", self.on_click)
        self.view.canvas.bind("<B1-Motion>", self.on_drag)
        self.view.canvas.bind("<ButtonRelease-1>", self.on_drop)

    def add_shape(self, shape_type: str):
        # Create shape in center of view (simplified)
        new_shape = ShapeModel(x=100, y=100, shape_type=shape_type)
        self.model.add_shape(new_shape)
        self.view.refresh_canvas(self.model)
        self.view.update_status(f"Added {shape_type}")

    def on_click(self, event):
        """Handle selection logic."""
        # Find the object under mouse
        # Tkinter returns 'current' tag or closest item ID
        clicked_item = self.view.canvas.find_closest(event.x, event.y, halo=2)
        tags = self.view.canvas.gettags(clicked_item)
        
        if tags and "shape" in tags:
            # The first tag is the UUID we stored in View.draw_shape
            shape_id = tags[0]
            self.model.selected_shape_id = shape_id
            
            # Prepare for dragging
            self.drag_data["item"] = shape_id
            self.drag_data["x"] = event.x
            self.drag_data["y"] = event.y
            
            self.view.update_status(f"Selected: {shape_id}")
        else:
            self.model.selected_shape_id = None
            self.view.update_status("Ready")
            
        self.view.refresh_canvas(self.model)

    def on_drag(self, event):
        """Handle movement logic."""
        shape_id = self.drag_data["item"]
        if shape_id:
            # Calculate delta
            dx = event.x - self.drag_data["x"]
            dy = event.y - self.drag_data["y"]
            
            # Update Model
            self.model.move_shape(shape_id, dx, dy)
            
            # Update 'last' position for next drag event
            self.drag_data["x"] = event.x
            self.drag_data["y"] = event.y
            
            # Efficiently move in View without full redraw (Performance tip!)
            # For now, we do full redraw for correctness in the skeleton phase
            self.view.refresh_canvas(self.model)

    def on_drop(self, event):
        self.drag_data["item"] = None
        self.view.update_status("Ready")