import tkinter as tk
from tkinter import ttk
from typing import Callable, Dict

class DiagramView(tk.Tk):
    """
    The Main Window. Composed of a Toolbar, a Canvas, and a Property Inspector.
    """
    def __init__(self):
        super().__init__()
        self.title("Flowchart Studio Pro")
        self.geometry("1000x800")
        
        # State: Map Model IDs to Tkinter Canvas IDs to track objects
        self.id_map: Dict[str, int] = {} 

        self._setup_ui()

    def _setup_ui(self):
        # 1. Toolbar (Top)
        self.toolbar = ttk.Frame(self, padding=5)
        self.toolbar.pack(side=tk.TOP, fill=tk.X)
        
        self.btn_rect = ttk.Button(self.toolbar, text="Add Rectangle")
        self.btn_rect.pack(side=tk.LEFT, padx=2)
        
        self.btn_circle = ttk.Button(self.toolbar, text="Add Circle")
        self.btn_circle.pack(side=tk.LEFT, padx=2)

        # 2. Status Bar (Bottom)
        self.statusbar = ttk.Label(self, text="Ready", relief=tk.SUNKEN, anchor=tk.W)
        self.statusbar.pack(side=tk.BOTTOM, fill=tk.X)

        # 3. Sidebar (Right) - Property Inspector
        self.sidebar = ttk.LabelFrame(self, text="Properties", width=200, padding=10)
        self.sidebar.pack(side=tk.RIGHT, fill=tk.Y)
        self.lbl_info = ttk.Label(self.sidebar, text="No Selection")
        self.lbl_info.pack()

        # 4. Canvas (Center)
        self.canvas = tk.Canvas(self, bg="white")
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

    def draw_shape(self, shape, is_selected: bool = False):
        """Draws or updates a shape on the canvas."""
        # Visual cues for selection
        outline_color = "blue" if is_selected else "black"
        outline_width = 2 if is_selected else 1

        if shape.shape_type == "rectangle":
            item_id = self.canvas.create_rectangle(
                shape.x, shape.y, 
                shape.x + shape.width, shape.y + shape.height,
                fill=shape.color, outline=outline_color, width=outline_width,
                tags=(shape.id, "shape")
            )
        else:
            item_id = self.canvas.create_oval(
                shape.x, shape.y, 
                shape.x + shape.width, shape.y + shape.height,
                fill=shape.color, outline=outline_color, width=outline_width,
                tags=(shape.id, "shape")
            )
        
        # Draw Text
        text_x = shape.x + shape.width / 2
        text_y = shape.y + shape.height / 2
        self.canvas.create_text(text_x, text_y, text=shape.text, tags=(shape.id, "text"))

    def refresh_canvas(self, model):
        """Complete redraw (optimization comes later)."""
        self.canvas.delete("all")
        for shape in model.shapes:
            is_selected = (shape.id == model.selected_shape_id)
            self.draw_shape(shape, is_selected)
            
    def update_status(self, message: str):
        self.statusbar.config(text=message)