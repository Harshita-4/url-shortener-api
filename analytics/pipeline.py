import os
import pandas as pd
from sqlalchemy import create_engine, text
from dotenv import load_dotenv
from datetime import datetime, timedelta

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")
engine = create_engine(DATABASE_URL)


def run_analytics():
    # look at clicks from the last hour only
    one_hour_ago = datetime.utcnow() - timedelta(hours=1)

    # pull all recent clicks into a dataframe
    query = f"""
        SELECT short_code, clicked_at 
        FROM clicks 
        WHERE clicked_at >= '{one_hour_ago}'
    """
    df = pd.read_sql(query, engine)

    if df.empty:
        print("No clicks in the last hour")
        return

    # round timestamps down to the hour
    df["hour"] = pd.to_datetime(df["clicked_at"]).dt.floor("h")

    # count clicks per URL per hour
    summary = df.groupby(
        ["short_code", "hour"]
    ).size().reset_index(name="total_clicks")

    # save the summary to analytics table
    summary.to_sql(
        "analytics",
        engine,
        if_exists="append",
        index=False
    )

    print(f"Analytics updated: {len(summary)} records processed")
    print(summary)


if __name__ == "__main__":
    run_analytics()