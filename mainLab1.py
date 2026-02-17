from sqlalchemy import create_engine, text
DATABASE_URL = "postgresql+psycopg2://postgres:postgres@localhost:5432/postgres"

def test_cnx():
    try:
        engine = create_engine(DATABASE_URL, echo=True)
        with engine.connect() as connection:
            result = connection.execute(text("SELECT 1"))
            print("Connection successful!")
        engine.dispose()
    except SQLAlchemyError as error:
        print(f"Error connecting to database: {error}")

if __name__ == "__main__":
    test_cnx()