"""Start the Mewije website on this computer: python run.py
Then open http://127.0.0.1:5000 (website) and http://127.0.0.1:5000/admin (admin panel)."""
from app import create_app

app = create_app()

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
