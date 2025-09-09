import os
import requests
import hashlib

save_dir = "Fetched_Images"
os.makedirs(save_dir, exist_ok=True)

def main():
    print("Welcome to the Ubuntu Image Fetcher")
    print("A tool for mindfully collecting images from the web\n")

downloaded_hashes = set()


urls = input("Enter image URLs (separate with spaces): ").strip().split()

for url in urls:
    print(f"\n🔎 Processing: {url}")
    try:
        response = requests.get(url, timeout=10, stream=True)
        response.raise_for_status()

        content_type = response.headers.get("Content-Type", "")
        if not content_type.startswith("image/"):
            print("❌ Skipped: URL is not an image.")
            continue

        content_length = response.headers.get("Content-Length")
        if content_length and int(content_length) > 5 * 1024 * 1024: 
            print("⚠️ Skipped: File too large (>5MB).")
            continue

        content = response.content

        file_hash = hashlib.sha256(content).hexdigest()
        if file_hash in downloaded_hashes:
            print("⚠️ Skipped: Duplicate image detected.")
            continue
        downloaded_hashes.add(file_hash)

        filename = url.split("/")[-1]
        if not filename:
            filename = "downloaded_image.jpg"

        filepath = os.path.join(save_dir, filename)

        base, ext = os.path.splitext(filepath)
        counter = 1
        while os.path.exists(filepath):
            filepath = f"{base}_{counter}{ext}"
            counter += 1

        with open(filepath, "wb") as f:
            f.write(content)

        print(f"✅ Saved: {filepath}")

    except requests.exceptions.MissingSchema:
        print("❌ Invalid URL. Please include http:// or https://")
    except requests.exceptions.HTTPError as e:
        print(f"❌ HTTP error: {e}")
    except requests.exceptions.ConnectionError:
        print("❌ Connection failed. Check your internet.")
    except requests.exceptions.Timeout:
        print("❌ Request timed out.")
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
