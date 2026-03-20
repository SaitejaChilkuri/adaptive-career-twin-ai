import asyncio
from app.core.graph_db import neo4j_db

MOCK_SKILLS = [
    ("Python", "Data Analysis"),
    ("Data Analysis", "Machine Learning"),
    ("Machine Learning", "Deep Learning"),
    ("Python", "Backend Development"),
    ("Backend Development", "FastAPI"),
    ("FastAPI", "Microservices"),
    ("React", "Next.js"),
    ("Next.js", "Full-Stack Development"),
    ("HTML", "React"),
    ("CSS", "React")
]

async def init_db():
    print("Connecting to Db...")
    await neo4j_db.connect()

    print("Seeding Skill Graph Prerequisite Relationships...")
    
    # We will use the async session context manager
    async with neo4j_db.driver.session() as session:
        # Create constraint for unique skill names
        await session.run("CREATE CONSTRAINT skill_name IF NOT EXISTS FOR (s:Skill) REQUIRE s.name IS UNIQUE")
        
        for prereq, skill in MOCK_SKILLS:
            query = """
            MERGE (p:Skill {name: $prereq})
            MERGE (s:Skill {name: $skill})
            MERGE (p)-[:PREREQUISITE_FOR]->(s)
            """
            await session.run(query, prereq=prereq, skill=skill)

    print("Seeding completed successfully!")
    await neo4j_db.close()

if __name__ == "__main__":
    asyncio.run(init_db())
