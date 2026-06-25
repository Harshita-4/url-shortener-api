import os
from fastapi import FastAPI, Depends, HTTPException
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from pydantic import BaseModel
from dotenv import load_dotenv

from app.database import get_db, engine
from app.models import URL, Click, Analytics, Base
from app.utils import generate_short_code

load_dotenv()

# create all tables if they dont exist yet
Base.metadata.create_all(bind=engine)

BASE_URL = os.getenv("BASE_URL", "http://localhost:8000")

# initialize the FastAPI app
app = FastAPI(title="URL Shortener API")


# this is what the user sends when they want to shorten a URL
class URLRequest(BaseModel):
    url: str


@app.get("/")
def home():
    return {"message": "Welcome to URL Shortener API"}


@app.post("/shorten")
def shorten_url(request: URLRequest, db: Session = Depends(get_db)):
    # check if this URL was already shortened before
    existing = db.query(URL).filter(
        URL.original_url == request.url
    ).first()

    if existing:
        # no need to create a new one, just return the existing short URL
        return {
            "short_url": f"{BASE_URL}/{existing.short_code}",
            "short_code": existing.short_code
        }

    # generate a new short code for this URL
    short_code = generate_short_code(request.url)

    # save it to the database
    new_url = URL(
        original_url=request.url,
        short_code=short_code
    )
    db.add(new_url)
    db.commit()
    db.refresh(new_url)

    return {
        "short_url": f"{BASE_URL}/{short_code}",
        "short_code": short_code
    }


@app.get("/stats/{short_code}")
def get_stats(short_code: str, db: Session = Depends(get_db)):
    # find the URL in our database
    url = db.query(URL).filter(URL.short_code == short_code).first()

    if not url:
        raise HTTPException(status_code=404, detail="Short URL not found")

    # get last 5 clicks for this URL
    recent_clicks = db.query(Click).filter(
        Click.short_code == short_code
    ).order_by(Click.clicked_at.desc()).limit(5).all()

    return {
        "original_url": url.original_url,
        "short_code": short_code,
        "total_clicks": url.click_count,
        "created_at": url.created_at,
        "recent_clicks": [c.clicked_at for c in recent_clicks]
    }


@app.get("/analytics/top")
def top_urls(db: Session = Depends(get_db)):
    # return top 10 most clicked URLs
    top = db.query(URL).order_by(
        URL.click_count.desc()
    ).limit(10).all()

    return [
        {
            "short_code": u.short_code,
            "original_url": u.original_url,
            "click_count": u.click_count
        }
        for u in top
    ]


@app.get("/{short_code}")
def redirect_url(short_code: str, db: Session = Depends(get_db)):
    # find the original URL
    url = db.query(URL).filter(URL.short_code == short_code).first()

    if not url:
        raise HTTPException(status_code=404, detail="Short URL not found")

    # log this click
    click = Click(short_code=short_code)
    db.add(click)

    # update the click counter
    url.click_count += 1
    db.commit()

    # redirect the user to the original URL
    return RedirectResponse(url=url.original_url)