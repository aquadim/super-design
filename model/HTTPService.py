from .Node import Node
from .enums import NodeType
import properties as p

# HTTP-сервис
class HTTPServiceNode(Node):
    emoji = "\N{GLOBE WITH MERIDIANS}"
    can_display_properties_page = True

    def __init__(self, name, Synonym, Comment, RootURL, ReuseSessions, SessionMaxAge):
        super().__init__(
            f"HTTPService.{name}",
            name,
            Synonym,
            Comment,
            NodeType.HTTP_SERVICE,
            []
        )
        self.RootURL = RootURL
        self.ReuseSessions = ReuseSessions
        self.SessionMaxAge = SessionMaxAge

        # Устанавливается отдельно
        self.Module = None

    def get_properties(self, configuration):
        return super().get_properties(configuration) + [
            p.Text("RootURL", self, self.RootURL),
            p.Enum("ReuseSessions", self, self.ReuseSessions),
            p.Num("SessionMaxAge", self, self.SessionMaxAge),
            p.SourceCode("Module", self, self.Module),
        ]