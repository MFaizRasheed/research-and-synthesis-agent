"""Script to run the FastAPI server."""

import subprocess
import sys
import time
import requests
import os


def main():
    # Fix Windows asyncio issue - set event loop policy before any asyncio operations
    if sys.platform == "win32":
        try:
            import asyncio
            asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())
        except Exception:
            pass  # Policy already set or not available

    # Get the venv python interpreter
    venv_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".venv", "Scripts")
    venv_python = os.path.join(venv_dir, "python")
    if sys.platform == "win32":
        venv_python += ".exe"

    # Fallback to current python if venv python doesn't exist
    if not os.path.exists(venv_python):
        venv_python = sys.executable

    # Get project directory
    project_dir = os.path.dirname(os.path.abspath(__file__))

    print(f"Starting API server with Python: {venv_python}")

    # Start the server
    process = subprocess.Popen(
        [venv_python, "-m", "uvicorn", "src.api.main:app", "--host", "0.0.0.0", "--port", "8000"],
        cwd=project_dir,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )

    # Wait for server to be ready
    print("Waiting for server to start...")
    for i in range(30):
        try:
            response = requests.get("http://localhost:8000/health", timeout=2)
            if response.status_code == 200:
                print("Server is ready!")
                break
        except requests.exceptions.ConnectionError:
            time.sleep(1)
        except requests.exceptions.Timeout:
            time.sleep(1)
    else:
        print("Server failed to start - killing process")
        process.terminate()
        process.wait()
        # Print any stderr output for debugging
        stdout, stderr = process.communicate(timeout=5)
        if stderr:
            print(f"Server stderr: {stderr.decode('utf-8', errors='replace')}")
        if stdout:
            print(f"Server stdout: {stdout.decode('utf-8', errors='replace')}")
        return

    # Test endpoints
    print("\n=== Testing Endpoints ===\n")

    # Root endpoint
    response = requests.get("http://localhost:8000/")
    print(f"GET / : {response.status_code}")
    print(f"Response: {response.json()}\n")

    # Health endpoint
    response = requests.get("http://localhost:8000/health")
    print(f"GET /health : {response.status_code}")
    print(f"Response: {response.json()}\n")

    # Test creating a research task
    response = requests.post(
        "http://localhost:8000/research",
        json={
            "topic": "AI developments this week",
            "style_guide": "default",
            "fetch_full_content": False,
            "search_provider": "tavily"
        }
    )
    print(f"POST /research : {response.status_code}")
    print(f"Response: {response.json()}\n")

    # Cleanup
    process.terminate()
    process.wait()
    print("Server stopped")


if __name__ == "__main__":
    main()