from core.model import DiagramModel
from ui.view import DiagramView
from ui.controller import DiagramController

if __name__ == "__main__":
    # Dependency Injection
    main_model = DiagramModel()
    main_view = DiagramView()
    
    # Controller ties them together
    app = DiagramController(main_model, main_view)
    
    # Start the GUI loop
    main_view.mainloop()