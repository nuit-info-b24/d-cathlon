from app import create_app

app = create_app()

if __name__ == "__main__":
    print("\n  KINETRA est lancé : http://127.0.0.1:5000   (Ctrl+C pour arrêter)\n")
    app.run(host="127.0.0.1", port=5000, debug=False)
