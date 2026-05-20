from mcp_agent.router import DataRouter


class DataClient:
    def __init__(self):
        self.router = DataRouter()

    def query(self, natural_language: str):
        return self.router.execute(natural_language)


def create_client():
    return DataClient()
