"""Offline/demo pipeline. No social platform is scraped here."""
import os
from datetime import datetime, timezone
from psycopg import connect

DB=os.getenv('DATABASE_URL','postgresql://fishing:fishing_dev_password@localhost:5432/fishing')

def run():
    with connect(DB) as conn:
        with conn.cursor() as cur:
            cur.execute('SELECT count(*) FROM species')
            species=cur.fetchone()[0]
            cur.execute('SELECT count(*) FROM fishing_spots')
            spots=cur.fetchone()[0]
    print({'pipeline':'demo','time':datetime.now(timezone.utc).isoformat(),'species':species,'spots':spots})

if __name__=='__main__': run()
