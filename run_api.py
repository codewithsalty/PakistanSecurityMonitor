"""Pakistan Security Monitor - FastAPI Server Launcher
Starts the FastAPI server for the Pakistan Security Monitor API
"""

import uvicorn
import sys
from pathlib import Path

# Add project root to Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

if __name__ == "__main__":
    print("🚀 Starting Pakistan Security Monitor API...")
    print("📍 Server will be available at: http://127.0.0.1:8003")
    print("📚 API Documentation: http://127.0.0.1:8003/docs")
    print("📖 Alternative Docs: http://127.0.0.1:8003/redoc")
    print("💚 Health Check: http://127.0.0.1:8003/health")
    print("-" * 50)
    
    try:
        uvicorn.run(
            "api.main:app",
            host="127.0.0.1",
            port=8003,
            reload=True,
            access_log=True,
            log_level="info"
        )
    except KeyboardInterrupt:
        print("\n🛑 Server stopped by user")
    except Exception as e:
        print(f"❌ Error starting server: {e}")
        sys.exit(1)