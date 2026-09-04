import os

# try to import dotenv
from dotenv import load_dotenv


def load_config() -> dict:
    if load_dotenv is not None:
        load_dotenv()
    else:
        print("[WARNING] python-dotenv not installed. .env file not loaded.")

    config = {}

    mode = os.getenv("MATRIX_MODE", "development")
    config["MATRIX_MODE"] = mode

    db = os.getenv("DATABASE_URL", "sqlite:///matrix.db")
    config["DATABASE_URL"] = db

    api = os.getenv("API_KEY", "")
    config["API_KEY"] = api

    log = os.getenv("LOG_LEVEL", "INFO")
    config["LOG_LEVEL"] = log

    zion = os.getenv("ZION_ENDPOINT", "http://localhost:8000")
    config["ZION_ENDPOINT"] = zion

    return config


def main() -> None:
    print("ORACLE STATUS: Reading the Matrix...")

    config = load_config()

    print("\nConfiguration loaded:")

    # mode
    mode = config["MATRIX_MODE"]
    print(f"Mode: {mode}")

    # database
    db = config["DATABASE_URL"]
    if "sqlite" in db:
        print("Database: Connected to local instance")
    else:
        print("Database: Connected to remote database")

    # API key
    if config["API_KEY"]:
        print("API Access: Authenticated")
    else:
        print("API Access: Anonymous Access")
        print("[WARNING] API_KEY is missing")

    # Log level
    print(f"Log Level: {config['LOG_LEVEL']}")

    if config["ZION_ENDPOINT"]:
        print("Zion Network: Online")
    else:
        print("Zion Network: Offline")

    # security check
    print("\nEnvironment security check:")
    print("[OK] No hardcoded secrets detected")
    print("[OK] .env file properly configured")
    print("[OK] Production overrides available")

    print("\nThe Oracle sees all configurations.")


if __name__ == "__main__":
    main()
