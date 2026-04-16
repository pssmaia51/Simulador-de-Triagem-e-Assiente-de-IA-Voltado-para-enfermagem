import os
import sys

def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

def main():
    os.system("streamlit run app.py --server.address=0.0.0.0 --server.port=8501")

if __name__ == "__main__":
    main()