"""
API Data Fetcher - Python Script
Fetches data from a public API, parses JSON, and supports search/filter.
Uses: JSONPlaceholder API (free, no key needed) - https://jsonplaceholder.typicode.com
Author: Intern Task 2
"""

import requests
import json
import logging
import datetime

# ─── Logging Setup ────────────────────────────────────────────────────────────
log_filename = f"api_fetcher_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler(log_filename),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

BASE_URL = "https://jsonplaceholder.typicode.com"

# ─── Helper: Pretty Print ─────────────────────────────────────────────────────
def print_separator():
    print("─" * 60)

def display_user(user):
    print_separator()
    print(f"  ID       : {user['id']}")
    print(f"  Name     : {user['name']}")
    print(f"  Username : {user['username']}")
    print(f"  Email    : {user['email']}")
    print(f"  Phone    : {user['phone']}")
    print(f"  Website  : {user['website']}")
    print(f"  City     : {user['address']['city']}")
    print(f"  Company  : {user['company']['name']}")

def display_post(post):
    print_separator()
    print(f"  Post ID  : {post['id']}")
    print(f"  User ID  : {post['userId']}")
    print(f"  Title    : {post['title']}")
    print(f"  Body     : {post['body'][:80]}...")

# ─── Feature 1: Fetch All Users ───────────────────────────────────────────────
def fetch_all_users():
    logger.info("Fetching all users from API...")
    try:
        response = requests.get(f"{BASE_URL}/users", timeout=10)
        response.raise_for_status()
        users = response.json()
        logger.info(f"Fetched {len(users)} users successfully.")
        print(f"\n{'='*60}")
        print(f"  ALL USERS ({len(users)} total)")
        print(f"{'='*60}")
        for user in users:
            display_user(user)
        print_separator()
    except requests.exceptions.ConnectionError:
        logger.error("No internet connection. Please check your network.")
    except requests.exceptions.Timeout:
        logger.error("Request timed out. Try again later.")
    except requests.exceptions.HTTPError as e:
        logger.error(f"HTTP error: {e}")
    except Exception as e:
        logger.error(f"Unexpected error: {e}")

# ─── Feature 2: Search User by Name ──────────────────────────────────────────
def search_user_by_name(keyword):
    logger.info(f"Searching users with keyword: '{keyword}'")
    try:
        response = requests.get(f"{BASE_URL}/users", timeout=10)
        response.raise_for_status()
        users = response.json()

        results = [u for u in users if keyword.lower() in u['name'].lower()
                   or keyword.lower() in u['username'].lower()]

        print(f"\n{'='*60}")
        print(f"  SEARCH RESULTS for '{keyword}' ({len(results)} found)")
        print(f"{'='*60}")

        if results:
            for user in results:
                display_user(user)
        else:
            print(f"  No users found matching '{keyword}'.")

        print_separator()
        logger.info(f"Search complete. Found {len(results)} result(s).")
    except requests.exceptions.ConnectionError:
        logger.error("No internet connection.")
    except Exception as e:
        logger.error(f"Error during search: {e}")

# ─── Feature 3: Fetch Posts by User ID ───────────────────────────────────────
def fetch_posts_by_user(user_id):
    logger.info(f"Fetching posts for user ID: {user_id}")
    try:
        response = requests.get(f"{BASE_URL}/posts", params={"userId": user_id}, timeout=10)
        response.raise_for_status()
        posts = response.json()

        print(f"\n{'='*60}")
        print(f"  POSTS BY USER ID {user_id} ({len(posts)} posts)")
        print(f"{'='*60}")

        if posts:
            for post in posts:
                display_post(post)
        else:
            print(f"  No posts found for user ID {user_id}.")

        print_separator()
        logger.info(f"Fetched {len(posts)} post(s) for user {user_id}.")
    except requests.exceptions.ConnectionError:
        logger.error("No internet connection.")
    except Exception as e:
        logger.error(f"Error fetching posts: {e}")

# ─── Feature 4: Filter Posts by Keyword ──────────────────────────────────────
def filter_posts_by_keyword(keyword):
    logger.info(f"Filtering all posts with keyword: '{keyword}'")
    try:
        response = requests.get(f"{BASE_URL}/posts", timeout=10)
        response.raise_for_status()
        posts = response.json()

        results = [p for p in posts if keyword.lower() in p['title'].lower()
                   or keyword.lower() in p['body'].lower()]

        print(f"\n{'='*60}")
        print(f"  POSTS MATCHING '{keyword}' ({len(results)} found)")
        print(f"{'='*60}")

        if results:
            for post in results:
                display_post(post)
        else:
            print(f"  No posts found matching '{keyword}'.")

        print_separator()
        logger.info(f"Filter complete. Found {len(results)} post(s).")
    except requests.exceptions.ConnectionError:
        logger.error("No internet connection.")
    except Exception as e:
        logger.error(f"Error filtering posts: {e}")

# ─── Feature 5: Save Results to JSON File ────────────────────────────────────
def save_to_file(data_type="users"):
    logger.info(f"Saving {data_type} data to file...")
    try:
        response = requests.get(f"{BASE_URL}/{data_type}", timeout=10)
        response.raise_for_status()
        data = response.json()

        filename = f"{data_type}_data.json"
        with open(filename, "w") as f:
            json.dump(data, f, indent=4)

        print(f"\n  ✅ Saved {len(data)} {data_type} to '{filename}'")
        logger.info(f"Saved {len(data)} {data_type} to {filename}")
    except Exception as e:
        logger.error(f"Error saving data: {e}")

# ─── Main Menu ────────────────────────────────────────────────────────────────
def main():
    print("=" * 60)
    print("       API DATA FETCHER - Task 2")
    print("       Source: jsonplaceholder.typicode.com")
    print("=" * 60)

    while True:
        print("\nWhat would you like to do?")
        print("  1. Fetch all users")
        print("  2. Search user by name")
        print("  3. Fetch posts by user ID")
        print("  4. Filter posts by keyword")
        print("  5. Save users/posts to JSON file")
        print("  6. Exit")

        choice = input("\nEnter your choice (1-6): ").strip()

        if choice == "1":
            fetch_all_users()
        elif choice == "2":
            keyword = input("Enter name or username to search: ").strip()
            search_user_by_name(keyword)
        elif choice == "3":
            try:
                uid = int(input("Enter user ID (1-10): ").strip())
                fetch_posts_by_user(uid)
            except ValueError:
                print("[ERROR] Please enter a valid number.")
        elif choice == "4":
            keyword = input("Enter keyword to filter posts: ").strip()
            filter_posts_by_keyword(keyword)
        elif choice == "5":
            dtype = input("Save 'users' or 'posts'? ").strip().lower()
            if dtype in ["users", "posts"]:
                save_to_file(dtype)
            else:
                print("[ERROR] Enter either 'users' or 'posts'.")
        elif choice == "6":
            print(f"\n✅ Exiting. Log saved to: {log_filename}")
            logger.info("User exited the program.")
            break
        else:
            print("[ERROR] Invalid choice. Please enter 1-6.")

if __name__ == "__main__":
    main()
