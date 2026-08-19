# run_demo.py
# Helper script to run the entire demo

import subprocess
import time
import sys
import os

def run_with_progress(command, description):
    print(f"\n🚀 {description}...")
    print(f"   Running: {command}")
    process = subprocess.Popen(command, shell=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    return process

def main():
    print("="*60)
    print("🤖 AGENTIC AI DEMO - OLLAMA SETUP")
    print("="*60)
    
    # Check if Ollama is running
    print("\n1️⃣ Checking Ollama...")
    check = subprocess.run("ollama --version", shell=True, capture_output=True, text=True)
    if check.returncode != 0:
        print("❌ Ollama is not installed or not in PATH.")
        print("   Please install Ollama from: https://ollama.com/download")
        print("   Then restart this script.")
        sys.exit(1)
    print(f"✅ {check.stdout.strip()}")
    
    # Check if model is downloaded
    print("\n2️⃣ Checking Qwen 2.5 model...")
    model_check = subprocess.run("ollama list | grep qwen2.5", shell=True, capture_output=True, text=True)
    if model_check.returncode != 0:
        print("📥 Model not found. Downloading qwen2.5:7b...")
        print("   This may take a few minutes depending on your internet speed.")
        subprocess.run("ollama pull qwen2.5:7b", shell=True)
    else:
        print(f"✅ {model_check.stdout.strip()}")
    
    # Start FastAPI server
    print("\n3️⃣ Starting FastAPI backend...")
    print("   Server will run at: http://localhost:8000")
    print("   Press Ctrl+C to stop all services.")
    time.sleep(2)
    
    # Start FastAPI
    backend = subprocess.Popen(
        "python main.py",
        shell=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE
    )
    
    time.sleep(3)
    
    print("\n4️⃣ Starting Streamlit frontend...")
    print("   UI will open at: http://localhost:8501")
    time.sleep(2)
    
    # Start Streamlit
    frontend = subprocess.Popen(
        "streamlit run streamlit_app.py",
        shell=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE
    )
    
    print("\n✅ Demo is running!")
    print("   📍 Backend: http://localhost:8000")
    print("   📍 Frontend: http://localhost:8501")
    print("\n   📋 Try these queries:")
    print("      - 'What is the status of order ORD-001?'")
    print("      - 'Show me my recent orders'")
    print("      - 'Hello, how are you?'")
    print("\n   Press Ctrl+C to stop both services.\n")
    
    try:
        # Wait for processes
        backend.wait()
        frontend.wait()
    except KeyboardInterrupt:
        print("\n🛑 Shutting down services...")
        backend.terminate()
        frontend.terminate()
        print("✅ Done.")

if __name__ == "__main__":
    main()