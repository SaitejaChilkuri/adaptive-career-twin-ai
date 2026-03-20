from neo4j import GraphDatabase, AsyncGraphDatabase
from app.core.config import settings

class Neo4jDB:
    def __init__(self):
        self.driver = None

    async def connect(self):
        self.driver = AsyncGraphDatabase.driver(
            settings.NEO4J_URI, 
            auth=(settings.NEO4J_USER, settings.NEO4J_PASSWORD)
        )
        print("Connected to Neo4j")

    async def close(self):
        if self.driver:
            await self.driver.close()
            print("Closed Neo4j connection")

    def get_session(self):
        if not self.driver:
            raise Exception("Neo4j driver not initialized")
        return self.driver.session()

neo4j_db = Neo4jDB()
