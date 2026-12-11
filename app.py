from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from typing import List
import random
from datetime import datetime

app = FastAPI(title="myAISky")

# Mount static files for images
app.mount("/static", StaticFiles(directory="images"), name="static")

# Mock Weather Data Model
class WeatherData(BaseModel):
    temperature: float
    condition: str
    humidity: int
    description: str
    timestamp: str

# Mock Weather Data Function
def get_mock_weather():
    conditions = ["Sunny", "Cloudy", "Rainy", "Snowy", "Clear"]
    return {
        "temperature": round(random.uniform(15.0, 30.0), 1),
        "condition": random.choice(conditions),
        "humidity": random.randint(30, 80),
        "description": "Current weather in the city.",
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }

@app.get("/api/weather", response_model=WeatherData)
async def get_weather():
    return get_mock_weather()

@app.get("/", response_class=HTMLResponse)
async def index():
    return f"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>myAISky - AI Weather & Agent Monitoring</title>
        <script src="https://cdn.tailwindcss.com"></script>
        <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700&display=swap" rel="stylesheet">
        <style>
            body {{
                margin: 0;
                padding: 0;
                font-family: 'Inter', sans-serif;
                background-image: url('/static/sky.jpg');
                background-size: cover;
                background-position: center;
                background-attachment: fixed;
                min-height: 100vh;
            }}
            .glass-card {{
                background: rgba(248, 245, 238, 0.85);
                backdrop-filter: blur(10px);
                border-radius: 1rem;
                box-shadow: 0 8px 32px 0 rgba(31, 38, 135, 0.15);
                border: 1px solid rgba(255, 255, 255, 0.18);
            }}
            .dark-panel {{
                background-color: #1e1e1e;
                color: #e0e0e0;
            }}
            .status-badge {{
                background-color: #10b981;
                color: white;
                padding: 4px 12px;
                border-radius: 9999px;
                font-size: 0.75rem;
                font-weight: bold;
            }}
        </style>
    </head>
    <body class="text-gray-800">
        <div class="container mx-auto px-4 py-8">
            <!-- Header -->
            <header class="flex justify-between items-center mb-10">
                <div>
                    <h1 class="text-4xl font-bold text-white drop-shadow-lg">myAISky</h1>
                    <p class="text-white opacity-80">AI Weather & Agent Monitoring Dashboard</p>
                </div>
                <div class="flex items-center gap-2">
                    <span class="status-badge">24/7 Sandbox Active</span>
                </div>
            </header>

            <!-- Main Content -->
            <main class="grid grid-cols-1 lg:grid-cols-3 gap-6">
                <!-- Top Stats (Full Width) -->
                <div class="lg:col-span-3 grid grid-cols-1 md:grid-cols-3 gap-4 mb-6">
                    <div class="glass-card p-6 text-center">
                        <p class="text-sm text-gray-500">Active Agents</p>
                        <p class="text-3xl font-bold">12</p>
                    </div>
                    <div class="glass-card p-6 text-center">
                        <p class="text-sm text-gray-500">Data Sync Rate</p>
                        <p class="text-3xl font-bold">98.2%</p>
                    </div>
                    <div class="glass-card p-6 text-center">
                        <p class="text-sm text-gray-500">Alert Level</p>
                        <p class="text-3xl font-bold text-orange-500">Low</p>
                    </div>
                </div>

                <!-- Left: Weather Analysis -->
                <div class="lg:col-span-2 glass-card p-8">
                    <h2 class="text-xl font-bold mb-4">Real-time Weather Analysis</h2>
                    <div class="space-y-4">
                        <div class="flex justify-between items-center">
                            <span>Current Temperature</span>
                            <span class="font-bold text-blue-600">24.5°C</span>
                        </div>
                        <div class="w-full bg-gray-200 rounded-full h-2.5">
                            <div class="bg-blue-600 h-2.5 rounded-full" style="width: 70%"></div>
                        </div>
                        <p class="text-sm text-gray-600">Trend: Stable. Humidity levels are within normal range.</p>
                    </div>
                </div>

                <!-- Right: AI Agent Log -->
                <div class="dark-panel p-6 rounded-xl shadow-xl">
                    <h2 class="text-xl font-bold mb-4 text-white">AI Agent Real-time Log</h2>
                    <div class="font-mono text-xs space-y-2 h-64 overflow-y-auto">
                        <p>[14:02:01] Agent_01: Initializing weather scan...</p>
                        <p>[14:02:05] Agent_01: Data retrieved successfully.</p>
                        <p>[14:02:10] Agent_02: Analyzing temperature trends...</p>
                        <p class="text-green-400">[14:02:15] System: All systems operational.</p>
                        <p class="animate-pulse">_</p>
                    </div>
                </div>

                <!-- Bottom: Manual Control Panel -->
                <div class="lg:col-span-3 glass-card p-6 mt-6">
                    <h2 class="text-lg font-bold mb-4">Manual Control Panel</h2>
                    <div class="flex flex-wrap gap-4">
                        <button class="bg-blue-600 text-white px-6 py-2 rounded-lg hover:bg-blue-700 transition">Sync Data</button>
                        <button class="bg-gray-800 text-white px-6 py-2 rounded-lg hover:bg-gray-900 transition">Generate Report</button>
                        <button class="border border-gray-300 px-6 py-2 rounded-lg hover:bg-gray-100 transition">Reset Dashboard</button>
                    </div>
                </div>
            </main>
        </div>
    </body>
    </html>
    """
