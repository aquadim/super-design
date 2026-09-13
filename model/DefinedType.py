from .Node import Node
from .enums import NodeType
import properties as p

# Определяемый тип
class DefinedTypeNode(Node):
    emoji = "🔗"
    can_display_properties_page = True

    def __init__(self, name, Synonym, Comment, Type):
        super().__init__(
            f"DefinedType.{name}",
            name,
            Synonym,
            Comment,
            NodeType.DEFINED_TYPE,
            []
        )
        self.Type = Type

    def get_properties(self, configuration):
        return super().get_properties(configuration) + [
            p.ObjType("Type", self, self.Type),
        ]