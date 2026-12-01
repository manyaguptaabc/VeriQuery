from src.config import (
    PROJECT_NAME,
    PROJECT_DESCRIPTION,
    APP_VERSION
)


def main():
    print("=" * 50)
    print(PROJECT_NAME)
    print(PROJECT_DESCRIPTION)
    print("Version:", APP_VERSION)
    print("=" * 50)
    print("Application started successfully!")


if __name__ == "__main__":
    main()