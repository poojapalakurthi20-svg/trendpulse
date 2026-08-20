import requests
import time
import json
import os
from datetime import datetime

BASE_URL = "https://hacker-news.firebaseio.com/v0"
HEADERS = {"User-Agent": "TrendPulse/1.0"}

CATEGORIES = {
    "technology": ["AI", "software", "tech", "code", "computer", "data", "cloud", "API", "GPU", "LLM"],
    "worldnews": ["war", "government", "country", "president", "election", "climate", "attack", "global"],
    "sports": ["NFL", "NBA", "FIFA", "sport", "game", "team", "player", "league", "championship"],
    "science": ["research", "study", "space", "physics", "biology", "discovery", "NASA", "genome"],
    "entertainment": ["movie", "film", "music", "Netflix", "game", "book", "show", "award", "streaming"],
}


def get_story_ids():
    """Fetch the top 500 Hacker News story IDs."""
    try:
        response = requests.get(
            f"{BASE_URL}/topstories.json",
            headers=HEADERS,
            timeout=10,
        )
        response.raise_for_status()
        return response.json()[:500]
    except requests.RequestException as error:
        print(f"Failed to fetch top stories: {error}")
        return []


def get_story(story_id):
    """Fetch one story's details from Hacker News."""
    try:
        response = requests.get(
            f"{BASE_URL}/item/{story_id}.json",
            headers=HEADERS,
            timeout=10,
        )
        response.raise_for_status()
        return response.json()
    except requests.RequestException as error:
        print(f"Failed to fetch story {story_id}: {error}")
        return None


def find_category(title):
    """Return the first matching category based on title keywords."""
    title_lower = title.lower()

    for category, keywords in CATEGORIES.items():
        for keyword in keywords:
            if keyword.lower() in title_lower:
                return category

    return None


def main():
    story_ids = get_story_ids()

    if not story_ids:
        print("No story IDs were collected.")
        return

    stories_by_category = {category: [] for category in CATEGORIES}

    # Fetch story details and classify them until all categories have 25 stories.
    for story_id in story_ids:
        if all(len(stories) >= 25 for stories in stories_by_category.values()):
            break

        story = get_story(story_id)

        if not story or story.get("type") != "story":
            continue

        title = story.get("title", "")
        category = find_category(title)

        if category is None or len(stories_by_category[category]) >= 25:
            continue

        stories_by_category[category].append({
            "post_id": story.get("id"),
            "title": title,
            "category": category,
            "score": story.get("score", 0),
            "num_comments": story.get("descendants", 0),
            "author": story.get("by", ""),
            "collected_at": datetime.now().isoformat(),
        })

    all_stories = []

    # Process categories and wait 2 seconds between category loops.
    for index, category in enumerate(CATEGORIES):
        all_stories.extend(stories_by_category[category])

        if index < len(CATEGORIES) - 1:
            time.sleep(2)

    os.makedirs("data", exist_ok=True)

    date_string = datetime.now().strftime("%Y%m%d")
    output_file = f"data/trends_{date_string}.json"

    with open(output_file, "w", encoding="utf-8") as file:
        json.dump(all_stories, file, indent=2, ensure_ascii=False)

    print(f"Collected {len(all_stories)} stories. Saved to {output_file}")


if __name__ == "__main__":
    main()
