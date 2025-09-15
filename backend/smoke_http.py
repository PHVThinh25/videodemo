
"""
Smoke HTTP test: gọi các endpoint chính để xác nhận backend chạy OK.

Chạy (server đang chạy uvicorn):
    $env:BASE_URL="http://localhost:8000"
    python smoke_http.py
"""
import os, requests

BASE = os.getenv("BASE_URL", "http://localhost:8000")
TOKEN = os.getenv("API_TOKEN", "")
headers = {"Authorization": f"Bearer {TOKEN}"} if TOKEN else {}

def get(path, stream=False):
    url = f"{BASE}{path}"
    print(f"\n=== GET {url}")
    r = requests.get(url, headers=headers, stream=stream, timeout=30)
    print("Status:", r.status_code)
    if stream:
        fn = path.strip("/").replace("/", "_") + ".csv"
        with open(fn, "wb") as f:
            for chunk in r.iter_content(8192):
                if chunk: f.write(chunk)
        print("Saved:", fn)
    else:
        try:
            print("Preview:", str(r.json())[:400])
        except Exception:
            print("Body:", r.text[:400])

def main():
    get("/analytics/overview")
    get("/analytics/platforms")
    get("/analytics/top-posts?limit=10")
    get("/analytics/export", stream=True)
    # Nếu có router media/videos list, bạn có thể mở thêm:
    # get("/media/")
    # get("/videos/")

if __name__ == "__main__":
    main()
