-- stores every URL that gets shortened
CREATE TABLE IF NOT EXISTS urls (
    id          SERIAL PRIMARY KEY,
    original_url TEXT NOT NULL,
    short_code  VARCHAR(10) UNIQUE NOT NULL,
    created_at  TIMESTAMP DEFAULT NOW(),
    click_count INT DEFAULT 0
);

-- stores every single click on a short URL
CREATE TABLE IF NOT EXISTS clicks (
    id          SERIAL PRIMARY KEY,
    short_code  VARCHAR(10) NOT NULL,
    clicked_at  TIMESTAMP DEFAULT NOW()
);

-- stores hourly analytics summary
CREATE TABLE IF NOT EXISTS analytics (
    id          SERIAL PRIMARY KEY,
    short_code  VARCHAR(10) NOT NULL,
    hour        TIMESTAMP NOT NULL,
    total_clicks INT DEFAULT 0
);