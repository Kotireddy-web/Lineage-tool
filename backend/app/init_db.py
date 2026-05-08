from app.core.database import engine, Base
from app.models.upload import Upload
from app.models.schema import TableRegistry, ColumnRegistry
from app.models.dependency import SQLDependency
from app.models.parsed_sql import ParsedQuery
from app.models.job import Job
from app.models.ai_report import AIReport

def init_db():
    print("Initializing database...")
    Base.metadata.create_all(bind=engine)
    print("Database initialized successfully.")

if __name__ == "__main__":
    init_db()
