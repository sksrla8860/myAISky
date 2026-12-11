import os
from datetime import datetime, timedelta
from pathlib import Path
from urllib.parse import unquote
import requests
from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from backend.database import init_db, insert_weather_log, fetch_weather_logs

app = FastAPI(title="myAISky")

BASE_DIR = Path(__file__).resolve().parent.parent
FRONTEND_DIR = BASE_DIR / "frontend"
IMAGES_DIR = BASE_DIR / "images"
FRONTEND_DIR.mkdir(parents=True, exist_ok=True)
IMAGES_DIR.mkdir(parents=True, exist_ok=True)

app.mount("/images", StaticFiles(directory=str(IMAGES_DIR)), name="images")
app.mount("/static", StaticFiles(directory=str(IMAGES_DIR)), name="static")
app.mount("/frontend", StaticFiles(directory=str(FRONTEND_DIR)), name="frontend")


def load_env_file() -> None:
    env_path = BASE_DIR / ".env"
    if env_path.exists():
        for line in env_path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                key, val = line.split("=", 1)
                os.environ.setdefault(key.strip(), val.strip())


load_env_file()

KMA_ENDPOINT = "https://apis.data.go.kr/1360000/VilageFcstInfoService_2.0/getUltraSrtNcst"
PTY_MAP = {
    "0": "맑음",
    "1": "비",
    "2": "비/눈",
    "3": "눈",
    "5": "빗방울",
    "6": "빗방울눈날림",
    "7": "눈날림",
}


def get_kma_base_datetime() -> tuple[str, str]:
    now = datetime.now()
    if now.minute < 10:
        now = now - timedelta(hours=1)
    return now.strftime("%Y%m%d"), now.strftime("%H00")


def fetch_kma_weather(nx: int = 55, ny: int = 127) -> dict:
    raw_key = os.getenv("KMA_SERVICE_KEY", "")
    service_key = unquote(raw_key)
    base_date, base_time = get_kma_base_datetime()

    params = {
        "serviceKey": service_key,
        "pageNo": 1,
        "numOfRows": 100,
        "dataType": "JSON",
        "base_date": base_date,
        "base_time": base_time,
        "nx": nx,
        "ny": ny,
    }

    try:
        resp = requests.get(KMA_ENDPOINT, params=params, timeout=10)
        if resp.status_code == 403:
            raise requests.HTTPError("403 Forbidden: KMA 인증키 또는 활용신청 상태 확인 필요", response=resp)
        resp.raise_for_status()

        items = resp.json()["response"]["body"]["items"]["item"]
        parsed = {item["category"]: item["obsrValue"] for item in items}

        temperature = float(parsed.get("T1H", 18.5))
        humidity = int(float(parsed.get("REH", 45)))
        wind_speed = float(parsed.get("WSD", 2.0))
        pty = str(parsed.get("PTY", "0"))
        condition_map = {"0": "맑음", "1": "비", "2": "비/눈", "3": "눈", "5": "빗방울", "6": "빗방울눈날림", "7": "눈날림"}
        condition = condition_map.get(pty, "맑음")

        saved = insert_weather_log(temperature=temperature, condition=condition)
        return {
            **saved,
            "humidity": humidity,
            "wind_speed": wind_speed,
            "nx": nx,
            "ny": ny,
            "base_date": base_date,
            "base_time": base_time,
            "source": "Korea Meteorological Administration (KMA)",
        }

    except Exception as exc:
        err_label = f"HTTP {exc.response.status_code}" if isinstance(exc, requests.HTTPError) and exc.response is not None else type(exc).__name__
        print(f"[CACHE FALLBACK] KMA API 예외 ({err_label}): {exc}")

        recent_logs = fetch_weather_logs(limit=1)
        if recent_logs:
            latest = recent_logs[0]
            return {
                "id": latest["id"],
                "temperature": latest["temperature"],
                "condition": f"{latest['condition']} (Cached)",
                "timestamp": latest["timestamp"],
                "humidity": 45,
                "wind_speed": 2.0,
                "nx": nx,
                "ny": ny,
                "base_date": base_date,
                "base_time": base_time,
                "source": f"SQLite Cache ({err_label})",
            }

        saved = insert_weather_log(temperature=18.5, condition="맑음 (Default Fallback)")
        return {
            **saved,
            "humidity": 45,
            "wind_speed": 2.0,
            "nx": nx,
            "ny": ny,
            "base_date": base_date,
            "base_time": base_time,
            "source": f"Default Fallback ({err_label})",
        }


@app.on_event("startup")
def on_startup() -> None:
    init_db()


@app.get("/")
def serve_dashboard():
    return FileResponse(FRONTEND_DIR / "index.html")


@app.get("/api/weather")
def get_weather():
    return fetch_kma_weather(nx=55, ny=127)


@app.get("/api/logs")
def get_logs(limit: int = 15):
    return {"logs": fetch_weather_logs(limit=limit)}
