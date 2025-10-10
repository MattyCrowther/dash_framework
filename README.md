# Dash Framework
A framework built on Dash Cytoscape that simplifies the development of interactive dashboards through an object-oriented architecture.

The goal of this framework is to make constructing complex, data-driven visualization systems more maintainable and scalable by introducing clear abstraction layers and reusable components. Instead of wiring layouts and callbacks procedurally, developers define modular classes — Dashboards, Visuals, and Builders — that encapsulate structure, logic, and data transformation.

This design promotes:

* Reusability: shared visual or layout logic can be inherited and extended across dashboards.
* Abstraction: separates data handling (Builder), visual generation (Visual), and app orchestration (Dashboard).
* Modularity: enables large applications to be composed of smaller, independently testable units.

In short, the framework transforms Dash development from ad-hoc script-style assembly into a structured O-O workflow, better suited for research tools, bioinformatics dashboards, and other multi-view visualization systems.

## Building a Dashboard with the Dash Framework

Overview: The provided Dash framework streamlines the creation of Plotly Dash apps (integrating dash-cytoscape for network graphs) by organizing code into three main components: a Dashboard, a Visualiser, and a Builder. Developers subclass these abstract base classes (`AbstractDash`, `AbstractVisual`, and `Builder`) to implement their own dashboard. In addition, interactivity is managed via Callback definitions. This tutorial will walk through creating a minimal example, demonstrating how to subclass and override each component. (Note: In this framework, you must override the Dashboard, Visual, and Builder classes with your own implementations.)

### 1. Subclassing the Dashboard (AbstractDash)

The Dashboard class orchestrates the app's layout and callbacks. To create a custom dashboard, subclass `AbstractDash` and provide your Visualiser instance to the base class constructor. The `AbstractDash` base sets up the underlying Dash app and expects a visualiser object (for generating content) as an argument. In your subclass, you will build the layout (using components from the visualiser) and define callbacks.

#### Key steps:

Initialize with a Visualiser: Call `super().__init__` with a new instance of your Visualiser class. You can also pass a name and other Dash app parameters. The base will store your visualiser (accessible via self.visualiser) and initialize the Dash app internally.

Build the layout: Use the framework's helper methods (like `create_graph`, `create_div`, `create_dropdown`, etc.) to compose your dashboard UI. Typically, you'll call your visualiser's `build()` method to get initial visualization data (e.g. graph elements and layout) and `get_style()` for styling. Then create UI components (graphs, controls, containers) accordingly.

Register callbacks: Define interactive behavior (e.g. what happens when a user selects an option) using the Callback classes, and add them via `self.add_callback()`. Finally, set the app layout with `self.set_layout(...)` and call `self.build()` to register the callbacks with Dash. At runtime, use `dashboard.run()` to start the server (which wraps Dash.run_server).

Below is a minimal example of a custom Dashboard class:

```python
from dash_framework.dashboards.abstract import AbstractDash
from dash_framework.dashboards.utility.callback_structs import Callback

class MyDashboard(AbstractDash):
    def __init__(self, data, name=None):
        # Initialize the base Dashboard with our Visualiser
        super().__init__(MyVisual(data), name=name)
        # Build initial visualization components
        layout, elements = self.visualiser.build()  # get layout & graph elements
        style = self.visualiser.get_style()         # get initial stylesheet
        graph = self.create_graph("my-graph",       # Cytoscape graph component
                                  elements=elements, layout=layout, stylesheet=style)
        # Add a dropdown to select graph layout algorithm
        dropdown = self.create_dropdown("layout_dropdown", 
                    options=[{"label": "Grid Layout", "value": "grid"},
                             {"label": "Circle Layout", "value": "circle"}],
                    value="grid")
        # Arrange components in a container (dropdown above the graph)
        main_layout = self.create_div("main-content", [dropdown, graph])
        # Define a callback: when dropdown value changes, update the graph layout
        callback = Callback(self.update_layout, 
                            inputs={"layout_dropdown": "value"}, 
                            outputs={"my-graph": "layout"})  
        self.add_callback(*callback.to_struct())    # register the callback with the Dashboard
        self.set_layout(main_layout)               # set the final layout for the app
        self.build()                               # finalize and register all callbacks

    def update_layout(self, new_layout):
        """Callback function to update graph layout based on dropdown selection."""
        return [self.visualiser.get_layout(new_layout)]
```

In this example, MyDashboard passes a MyVisual instance to `AbstractDash` and then uses it to create the UI. We added a dropdown (layout_dropdown) and a Cytoscape graph (my-graph), and defined a callback so that changing the dropdown updates the graph's layout property. We used the framework's Callback class to specify the input (layout_dropdown.value) and output (my-graph.layout) tied to the update_layout method. Finally, we set the layout and called `build()` to register the callback with the Dash app.

Note: The `AbstractDash` base provides utility methods (`create_div`, `create_button`, `create_graph`, etc.) to simplify building common UI elements, and manages a list of callbacks. When you call `build()`, it iterates through all added callbacks and attaches them to the Dash app, so they become active. Ensure that all callbacks are added before calling `build()`.

### 2. Implementing a Custom Visualiser (AbstractVisual)
The Visualiser (or Visual) class encapsulates how your data is converted into visual components (nodes, edges, styles for the network graph, etc.). You create a subclass of `AbstractVisual` to define this behavior. Typically, the Visualiser uses a Builder to produce the raw graph elements, and a set of handler classes to apply layouts, labels, colors, shapes, etc. The base `AbstractVisual` already implements many methods (`build()`, `get_layout()`, `get_style()`, etc.) that you can use or override.

#### Key points:
Subclass and provide a Builder: In your Visualiser’s `__init__`, instantiate a Builder (see next section) with your data, then call `super().__init__(builder, ...)` to initialize the base class. You may pass custom handler instances for layout, labeling, coloring, etc., or omit them to use the framework’s defaults. If you don't provide specific handlers, the framework will automatically use default ones (e.g. `LayoutHandler`, `NodeLabelHandler`, `NodeColorHandler`, etc.) tied to your builder.

Leverage base methods: By default, `AbstractVisual.build()` will fetch the graph elements from the builder and apply all handlers sequentially (layout, labels, colors, sizes, shapes) to produce the final Cytoscape elements and a stylesheet. It returns a tuple (layout, elements) which the Dashboard can use to create the graph component. You typically do not need to override `build()` unless you want to inject parameters (e.g. the example Visual overrides `build(view_builder=...)` to allow switching graph data views). Methods like g`et_layout(layout_type)`, `get_style()`, and others are available to retrieve specific configurations:

`get_layout(type)` – returns a layout config dict (e.g. for "grid" or "circle" layouts) using the layout handler.

`get_style()` – returns the current Cytoscape stylesheet (list of style dicts) for the visual.

`get_view_elements()` – gets the raw nodes and edges from the builder (usually not called directly; used internally by build()).

`get_visual_options()` or `get_layout_options()` – returns available options for different handlers (useful for populating UI controls if needed).

Override or extend if needed: You can add helper methods or override base class methods if your visualization requires custom logic. For a simple use-case, you might rely on the base class entirely.

A minimal Visualiser example:
```python
from dash_framework.visual.abstract import AbstractVisual

class MyVisual(AbstractVisual):
    def __init__(self, data):
        # Initialize with a custom Builder that knows how to handle `data`
        builder = MyBuilder(data)
        # Use default handlers (no custom handlers passed)
        super().__init__(builder)
        # (Optional: could set up additional attributes or handlers here)

    # (Optional overrides or new methods could be defined here as needed)
```
In this example, MyVisual simply creates a `MyBuilder` (defined below) with the data source and calls the base constructor. Because we didn't specify any handlers, `AbstractVisual` will instantiate default handlers for layout, labels, colors, etc., which apply generic styling to the graph. The base `build()` method will use `MyBuilder` to get the graph elements and then automatically add node labels, edge labels, color classes, etc., returning the final elements and a layout. The MyDashboard can then call `my_visual.build()` to get these components for rendering.

### 3. Implementing a Builder (Data Preparation)

The Builder class is responsible for preparing the raw data (nodes, edges, and any other info) that the Visualiser will use to construct the visualization. The framework provides a base Builder class which you can subclass to customize how your data is loaded or transformed. In many cases, the Builder uses an internal View (wrapping a `NetworkX` graph) to manage nodes and edges. However, for simple scenarios you can override methods to directly supply elements.

#### Key points:

Subclass Builder: At minimum, implement the logic to produce node and edge elements in the format Dash Cytoscape expects (each node/edge as a dict with data and optional classes). By default, `Builder.get_view_elements()` will iterate over a View's nodes and edges, calling helper methods _build_node and `_build_edge` on each. If you use the View approach, you should populate `self.view` (a NetworkX graph via the base View class) with your data in the builder’s constructor or a `build()` method. Alternatively, you can override `get_view_elements` entirely to return a custom list of element dicts without using a View.

Use `_build_node` and `_build_edge`: The base class provides default implementations to convert a Node and Edge object into the Cytoscape element dict format. You can override these if you need custom data on nodes/edges. In a simple case, you might not need to override them if you follow the expected Node/Edge structures.

For a minimal example, we will override get_view_elements to produce a static small graph (two nodes and one edge) without requiring an external data source or NetworkX graph:
```python
from dash_framework.builder.abstract import Builder

class MyBuilder(Builder):
    def __init__(self, data=None):
        super().__init__(data)  
        # (If using a View/NetworkX, initialize or populate self.view here. 
        # In this simple case, we'll directly provide elements in get_view_elements.)

    def get_view_elements(self, sub_view=None):
        # Return a list of node and edge element dicts for Cytoscape
        nodes = [
            {"data": {"id": "A"}, "classes": "top-center"},   # Node A
            {"data": {"id": "B"}, "classes": "top-center"}    # Node B
        ]
        edges = [
            {"data": {"source": "A", "target": "B", "id": "A-B"}, 
             "classes": "center-right"}                      # Edge from A to B
        ]
        return nodes + edges
```

In this MyBuilder, we override `get_view_elements` to ignore the internal View and simply return predefined elements. Each node has an id and a CSS class ("top-center"), and the edge has source, target, and an id (with class "center-right"). These classes correspond to styling rules (for example, "top-center" might position the node’s label above it, and "center-right" might style the edge or its label) as defined in the framework’s default stylesheet. By using the same class names as the base `_build_node/_build_edge`, we ensure the default style applies. If you were using a dynamic data source, you could populate a NetworkX graph in self.view and rely on the inherited `get_view_elements` to build elements automatically.

Note: Implementing a Builder is optional if your visualisation is trivial, but in practice it’s very useful for separating data concerns. For complex apps, you might create multiple builder classes (e.g. different ways to build a graph) and have your Visualiser switch between them. In our simple example, one builder is sufficient.

### 4. Defining Callbacks for Interactivity

Interactivity in this framework is handled by the Callback and Callbacks classes (found under dashboards.utility.callback_structs). Instead of using Dash’s decorator syntax, you define callbacks as objects that link input components to output components and a function to execute. The Callbacks container class simply holds multiple Callback objects and makes them accessible by name.

#### How to define a callback:

Use the Callback class: Each Callback is initialized with the callback function (a method or function you write) and dictionaries of inputs and outputs (and optional states). The keys of these dictionaries are component IDs and the values are the property names. For example, 
```python
Callback(self.update_layout, inputs={"layout_dropdown": "value"}, outputs={"my-graph": "layout"})
``` 
defines a callback that takes the value of the component with id "layout_dropdown" and sets it to the layout property of the component with id "my-graph".

Group with Callbacks (optional): If you have multiple callbacks, you can create a Callbacks subclass or instance to collect them. You pass named Callback objects to Callbacks(...) which will allow you to reference them as attributes (e.g. cbs.update_legend in the example). This grouping is optional but can make managing many callbacks cleaner. In our minimal case, we have just one callback, so we didn't need to use a Callbacks container explicitly.

Register the callbacks: Once the Callback objects are created, add them to the Dashboard via dashboard.add_callback`(*callback.to_struct())`. The `to_struct()` method converts the callback into the tuple format the Dashboard expects internally. You can loop through a Callbacks container to add all callbacks it contains (as shown in the framework’s example). After adding callbacks, call `dashboard.build()` to register them with the Dash app.

We already demonstrated a callback in the MyDashboard snippet above (`update_layout`). If we had more, we could do something like:

### Suppose we have multiple callbacks to add (illustrative example)
```python
cbs = Callbacks(
    update_layout = Callback(self.update_layout, inputs={"layout_dropdown": "value"}, outputs={"my-graph": "layout"}),
    do_something = Callback(self.some_action, inputs={"some_button": "n_clicks"}, outputs={"output_div": "children"})
)
# Register all callbacks in the Callbacks container
for _, cb in cbs:  
    self.add_callback(*cb.to_struct())
```

In the framework’s provided example, the `DashBoardCallbacks` class (a subclass of Callbacks) is used to define several callbacks, and then each is added to the Dashboard in a loop. For a simple app, you can also skip the loop and add callbacks one by one as we did with layout_callback in MyDashboard.

Important: The callback function you provide should return outputs in the order and format corresponding to the defined outputs. For instance, if a callback has one output property, return a single value or a list with one item. If it has multiple outputs, return a tuple/list of values matching the sequence of output components. In our update_layout example, the callback returns a one-item list [new_layout_dict] because the output is a single property (my-graph.layout). If you had two outputs, you might return something like `[val1, val2]` or `(val1, val2)`.

### 5. Putting It All Together and Running the App

After defining your Dashboard, Visualiser, and Builder classes (and any callbacks), using the system is straightforward. For example:

#### Instantiate the dashboard with your data (if any data is needed for Visual/Builder)
```python
app = MyDashboard(data=my_data, name="My Dashboard")
app.run()  # runs the Dash server (debug mode by default)
```

This will launch the Dash application at the default localhost address. The layout we constructed in MyDashboard will be rendered, and our callback(s) will be active. In the minimal example above, you would see a dropdown and a Cytoscape graph. Changing the dropdown from "Grid Layout" to "Circle Layout" would trigger the update_layout callback, which computes a new layout via `visualiser.get_layout(...)` and updates the graph accordingly.

### Summary
Using the Dash framework involves subclassing its abstract components and implementing specific logic for your application. We created MyDashboard, MyVisual, and MyBuilder to define a simple dashboard. The Dashboard class handles app initialization, layout assembly, and callback registration. The Visual class produces the content (network graph elements and style) using a Builder. The Builder provides raw data for the Visual (in our case, static nodes and edges). Finally, callbacks tie UI interactions to updates in the Visual. By following this structure, you can cleanly separate concerns and build complex interactive dashboards with minimal boilerplate, while still having the flexibility to extend or override any part of the framework as needed.

References: The code snippets and approach above are based on the provided Dash framework structure and the example in the repository. The framework’s base classes (`AbstractDash`, `AbstractVisual`, etc.) define the required interfaces and default behaviors that we leveraged. For more details, refer to the framework’s example implementation and inline documentation in the source code.