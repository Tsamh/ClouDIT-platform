from arango.exceptions import DatabaseCreateError, CollectionCreateError
from config.arango import ArangoConfig
from factory.factory_arango import ArangoFactory


class ArangoInitializer:
    """
    Initializes ArangoDB infrastructure:
    - database
    - collections
    - edge collections
    - graph
    """

    def __init__(self):
        self.config = ArangoConfig()

        self.client = ArangoFactory.create_client(self.config)

        self.sys_db = self.client.db(
            "_system",
            username=self.config.user,
            password=self.config.password
        )

        self.db = None

    # DATABASE
    def ensure_database(self):
        """
        Create database if it does not exist.
        """

        if not self.sys_db.has_database(self.config.database):

            self.sys_db.create_database(self.config.database)
            # print(f"📦 Database created: {self.config.database}")

        # else:
            # print(f"📦 Database exists: {self.config.database}")

        self.db = self.client.db(
            self.config.database,
            username=self.config.user,
            password=self.config.password
        )

    # COLLECTIONS
    def ensure_collections(self):
        """
        Create document + edge collections if missing.
        """

        for col in self.config.get_all_document_collections():

            if not self.db.has_collection(col):
                self.db.create_collection(col)
            #     print(f"📦 Collection created: {col}")
            # else:
            #     print(f"📦 Collection exists: {col}")

        for edge in self.config.get_all_edge_collections():

            if not self.db.has_collection(edge):
                self.db.create_collection(edge, edge=True)
            #     print(f"🔗 Edge collection created: {edge}")
            # else:
            #     print(f"🔗 Edge collection exists: {edge}")

    # GRAPH
    def ensure_graph(self):
        """
        Create graph if it does not exist.
        """

        if self.db.has_graph(self.config.graph_name):
            # print(f"📊 Graph exists: {self.config.graph_name}")
            return

        edge_definitions = [
            {
                "edge_collection": edge,
                "from_vertex_collections": self.config.collections,
                "to_vertex_collections": self.config.collections,
            }
            for edge in self.config.edge_collections
        ]

        self.db.create_graph(
            name=self.config.graph_name,
            edge_definitions=edge_definitions
        )

        print(f"📊 Graph created: {self.config.graph_name}")

    # RUN
    def run(self):
        """
        Full initialization pipeline.
        """

        print("🚀 Starting Arango initialization...")

        self.ensure_database()
        self.ensure_collections()
        self.ensure_graph()

        print("✅ Arango initialization completed")