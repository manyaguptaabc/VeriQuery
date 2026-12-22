# VeriQuery Project Configuration

from dotenv import load_dotenv
import os

load_dotenv()

PROJECT_NAME = "VeriQuery"
PROJECT_DESCRIPTION = "AI-Powered Business Intelligence Platform"
APP_VERSION = "1.0.0"

DEBUG = os.getenv("DEBUG", "False").lower() == "true"

# PostgreSQL Database Configuration

DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = int(os.getenv("DB_PORT", "5432"))
DB_NAME = os.getenv("DB_NAME", "veriquery")
DB_USER = os.getenv("DB_USER", "postgres")
DB_PASSWORD = os.getenv("DB_PASSWORD")

if not DB_PASSWORD:
    raise ValueError("Database password is missing. Check your .env file.")

READONLY_DB_USER = os.getenv("READONLY_DB_USER", "veriquery_readonly")
READONLY_DB_PASSWORD = os.getenv("VERIQUERY_READONLY_PASSWORD")