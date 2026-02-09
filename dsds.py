import tkinter as tk
from tkinter import simpledialog, colorchooser

class AdvancedDiagrammer:
    def __init__(self, root):
        self.root = root
        self.root.title("Python Flowchart Pro")
        self.root.geometry("1100x800")
        
        # State Management
        self.tool = "rectangle"
        self.selected_id = None
        self.start_coords = (0, 0)
        self.grid_size = 5
        self.colors = {"bg": "#ffffff", "shape": "#e1f5fe", "stroke": "#263238", "highlight": "#ff5252"}

        self._setup_ui()
        self._bind_events()

    def _setup_ui(self):
        # Toolbar with a more modern look
        self.toolbar = tk.Frame(self.root, bg="#263238", padx=10, pady=10)
        self.toolbar.pack(side=tk.LEFT, fill=tk.Y)

        tk.Label(self.toolbar, text="TOOLS", fg="white", bg="#263238", font=("Arial", 10, "bold")).pack(pady=10)
        
        tools = [("Selection", "move"), ("Process", "rectangle"), 
                 ("Decision", "diamond"), ("Terminal", "oval"), ("Flow", "line")]

        for text, mode in tools:
            btn = tk.Button(self.toolbar, text=text, width=12, command=lambda m=mode: self.set_tool(m),
                            relief=tk.FLAT, bg="#37474f", fg="white", activebackground="#4f5b62")
            btn.pack(pady=2, fill=tk.X)

        tk.Frame(self.toolbar, height=2, bg="#4f5b62").pack(fill=tk.X, pady=15)
        
        # Actions
        tk.Button(self.toolbar, text="Bring Front", command=self.bring_to_front, bg="#455a64", fg="white").pack(fill=tk.X, pady=2)
        tk.Button(self.toolbar, text="Send Back", command=self.send_to_back, bg="#455a64", fg="white").pack(fill=tk.X, pady=2)
        tk.Button(self.toolbar, text="Clear All", command=lambda: self.canvas.delete("all"), bg="#c62828", fg="white").pack(fill=tk.X, pady=10)

        # Canvas with Grid
        self.canvas = tk.Canvas(self.root, bg="white", highlightthickness=0)
        self.canvas.pack(fill=tk.BOTH, expand=True)
        self._draw_grid()

    def _draw_grid(self):
        for x in range(0, 2000, self.grid_size):
            self.canvas.create_line(x, 0, x, 2000, fill="#f0f0f0", tags="grid")
        for y in range(0, 2000, self.grid_size):
            self.canvas.create_line(0, y, 2000, y, fill="#f0f0f0", tags="grid")
        self.canvas.tag_lower("grid")

    def _bind_events(self):
        self.canvas.bind("<ButtonPress-1>", self.on_press)
        self.canvas.bind("<B1-Motion>", self.on_drag)
        self.canvas.bind("<ButtonRelease-1>", self.on_release)
        self.canvas.bind("<Double-Button-1>", self.on_double_click)
        self.root.bind("<Delete>", self.delete_selected)
        self.root.bind("<Escape>", lambda e: self.set_tool("move"))

    def set_tool(self, mode):
        self.tool = mode
        self.deselect()

    def _snap(self, val):
        return round(val / self.grid_size) * self.grid_size

    def on_press(self, event):
        self.start_coords = (self._snap(event.x), self._snap(event.y))
        
        if self.tool == "move":
            item = self.canvas.find_closest(event.x, event.y)
            if item and "grid" not in self.canvas.gettags(item):
                self.select_item(item[0])
        else:
            self.deselect()

    def select_item(self, item_id):
        self.deselect()
        self.selected_id = item_id
        # Visual highlight
        self.canvas.itemconfig(item_id, outline=self.colors["highlight"], width=3)

    def deselect(self):
        if self.selected_id:
            self.canvas.itemconfig(self.selected_id, outline=self.colors["stroke"], width=1)
            self.selected_id = None

    def on_drag(self, event):
        sx, sy = self.start_coords
        ex, ey = self._snap(event.x), self._snap(event.y)

        if self.tool == "move" and self.selected_id:
            dx, dy = ex - sx, ey - sy
            self.canvas.move(self.selected_id, dx, dy)
            self.canvas.move(f"text_{self.selected_id}", dx, dy)
            self.start_coords = (ex, ey)
            return

        # Preview Drawing logic...
        self.canvas.delete("preview")
        self._create_shape(sx, sy, ex, ey, tags="preview")

    def on_release(self, event):
        if self.tool != "move":
            sx, sy = self.start_coords
            ex, ey = self._snap(event.x), self._snap(event.y)
            if sx != ex and sy != ey:
                new_id = self._create_shape(sx, sy, ex, ey)
                self.select_item(new_id)
            self.canvas.delete("preview")

    def _create_shape(self, x1, y1, x2, y2, tags=None):
        c = self.colors
        if self.tool == "rectangle":
            return self.canvas.create_rectangle(x1, y1, x2, y2, outline=c["stroke"], fill=c["shape"], width=2, tags=tags)
        elif self.tool == "oval":
            return self.canvas.create_oval(x1, y1, x2, y2, outline=c["stroke"], fill="#fff9c4", width=2, tags=tags)
        elif self.tool == "line":
            return self.canvas.create_line(x1, y1, x2, y2, fill=c["stroke"], width=2, arrow=tk.LAST, tags=tags)
        elif self.tool == "diamond":
            mx, my = (x1 + x2) / 2, (y1 + y2) / 2
            return self.canvas.create_polygon([mx, y1, x2, my, mx, y2, x1, my], outline=c["stroke"], fill="#f3e5f5", width=2, tags=tags)

    def on_double_click(self, event):
        item = self.canvas.find_closest(event.x, event.y)[0]
        if item and "grid" not in self.canvas.gettags(item):
            text = simpledialog.askstring("Label", "Enter text:")
            if text:
                coords = self.canvas.coords(item)
                # Oprava: Rozdělení na přehledný výpočet středu
                if len(coords) == 4: # Obdélník, ovál
                    cx = (coords[0] + coords[2]) / 2
                    cy = (coords[1] + coords[3]) / 2
                else: # Polygon (kosočtverec) nebo čára
                    cx = (min(coords[::2]) + max(coords[::2])) / 2
                    cy = (min(coords[1::2]) + max(coords[1::2])) / 2
                
                self.canvas.create_text(cx, cy, text=text, font=("Segoe UI", 9, "bold"), tags=(f"text_{item}", "label"))

    def delete_selected(self, event=None):
        if self.selected_id:
            self.canvas.delete(f"text_{self.selected_id}")
            self.canvas.delete(self.selected_id)
            self.selected_id = None

    def bring_to_front(self):
        if self.selected_id:
            self.canvas.tag_raise(self.selected_id)
            self.canvas.tag_raise(f"text_{self.selected_id}")

    def send_to_back(self):
        if self.selected_id:
            self.canvas.tag_lower(self.selected_id)
            self.canvas.tag_raise("grid") # Keep grid at the absolute bottom

if __name__ == "__main__":
    root = tk.Tk()
    app = AdvancedDiagrammer(root)
    root.mainloop()