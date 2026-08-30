import db_utils

def init_table():
    conn = db_utils.get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS scheduled_posts (
                    schedule_id SERIAL PRIMARY KEY,
                    draft_id INTEGER REFERENCES drafts(draft_id),
                    scheduled_timestamp TIMESTAMP NOT NULL,
                    status VARCHAR(50) DEFAULT 'pending',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
            """)
            conn.commit()
            print("Successfully created scheduled_posts table.")
    except Exception as e:
        print(f"Error creating table: {e}")
    finally:
        conn.close()

if __name__ == "__main__":
    init_table()
