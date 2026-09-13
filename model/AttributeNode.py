from .Node import Node
from .StoreNode import StoreNode
from .enums import NodeType, StorageType
import properties as p

# Реквизит
class AttributeNode(Node):
    emoji = '➖'
    can_display_properties_page = False

    def __init__(
        self,
        name,
        Synonym,
        Comment,
        ParentNode,
        Type,
        PasswordMode,
    ):
        ID = f"{ParentNode.id}.Attribute.{name}"

        super().__init__(
            ID,
            name,
            Synonym,
            Comment,
            NodeType.ATTRIBUTE,
            []
        )
        self.ParentNode = ParentNode
        self.Type = Type
        self.PasswordMode = PasswordMode

    def get_properties(self, configuration):
        print(self.Type)
        return super().get_properties(configuration) + [
            p.ObjType("Type", self, self.Type),
            p.Bool("PasswordMode", self, self.PasswordMode),
        ]