import dash_cytoscape as cyto
cyto.load_extra_layouts()
from dash_framework.visual.abstract import AbstractVisual
from example.builder.net_vis_view_builder import NetVisViewBuilder
from example.visual.handlers.layout import NetVisLayoutHandler
from example.visual.handlers.label import NetVisNodeLabelHandler
from example.visual.handlers.label import NetVisEdgeLabelHandler
from example.visual.handlers.color import NetVisNodeColorHandler
from example.visual.handlers.color import NetVisEdgeColorHandler
from example.visual.handlers.size import NetVisSizeHandler
from example.visual.handlers.shape import NetVisNodeShapeHandler
from example.visual.handlers.shape import NetVisEdgeShapeHandler

class NetVisViewVisual(AbstractVisual):
    def __init__(self,storage):
        builder = NetVisViewBuilder(storage)
        super().__init__(builder,
                         layout_handler=NetVisLayoutHandler(),
                         node_label_handler=NetVisNodeLabelHandler(builder),
                         edge_label_handler=NetVisEdgeLabelHandler(builder),
                         node_colour_handler=NetVisNodeColorHandler(builder),
                         edge_colour_handler=NetVisEdgeColorHandler(builder),
                         size_handler=NetVisSizeHandler(builder),
                         node_shape_handler=NetVisNodeShapeHandler(builder),
                         edge_shape_handler=NetVisEdgeShapeHandler(builder))
        
    def get_view_options(self):
        return self._builder.get_builder_options()
    
    def set_view(self,view_builder=None):
        return self._builder.set_view(view_builder=view_builder)
        
    def build(self,view_builder=None):
        self.set_view(view_builder=view_builder)
        return super().build()