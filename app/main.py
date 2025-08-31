from app.database import Base, engine
from app.api.endpoints import create_app

# make sure tables are present before starting
Base.metadata.create_all(bind=engine)

app = create_app()
