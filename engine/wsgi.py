"""Entry point of the Engine. gunicorn uses `wsgi:app`, PyCharm runs this file."""

import os

from app import create_app

app = create_app()


def main() -> None:
    """Starts the Flask development server (local work only)."""
    port = int(os.environ.get("ENGINE_PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)


if __name__ == "__main__":
    main()
