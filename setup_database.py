# setup_database.py
from config import get_db_engine
from sqlalchemy import text

def create_tables():
    """Execute the schema.sql file to create all tables"""
    print("🏗️  Creating database tables...")
    
    engine = get_db_engine()
    if not engine:
        print("❌ Could not connect to database")
        return
    
    try:
        # Read the schema.sql file
        with open('schema.sql', 'r') as f:
            schema_sql = f.read()
        
        # Execute the SQL
        with engine.connect() as conn:
            # Split by semicolons to execute each statement separately
            statements = schema_sql.split(';')
            for statement in statements:
                statement = statement.strip()
                if statement:  # Skip empty statements
                    print(f"Executing: {statement[:50]}...")
                    conn.execute(text(statement))
            conn.commit()
        
        print("✅ SUCCESS! All tables created.")
        print("   - idx_stocks")
        print("   - daily_prices")
        print("   - financial_metrics")
        
    except Exception as e:
        print(f"❌ ERROR creating tables: {e}")
    finally:
        engine.dispose()

if __name__ == "__main__":
    create_tables()