from __future__ import annotations

import math
import os
from datetime import date, datetime
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from dotenv import load_dotenv
from neo4j import GraphDatabase
from pymongo import MongoClient

PROJECT_ROOT = Path(__file__).resolve().parents[2]
PNG_EXPORT_DIR = PROJECT_ROOT / "exports" / "png"


def load_settings() -> None:
    load_dotenv()


def get_mongo_db():
    load_settings()
    mongo_uri = os.getenv("MONGO_URI")
    mongo_db_name = os.getenv("MONGO_DB_NAME")

    if not mongo_uri or not mongo_db_name:
        raise ValueError("MONGO_URI ou MONGO_DB_NAME manquant dans .env")

    client = MongoClient(mongo_uri)
    return client[mongo_db_name]


def get_neo4j_driver():
    load_settings()
    neo4j_uri = os.getenv("NEO4J_URI")
    neo4j_user = os.getenv("NEO4J_USER")
    neo4j_password = os.getenv("NEO4J_PASSWORD")

    if not neo4j_uri or not neo4j_user or not neo4j_password:
        raise ValueError("Variables Neo4j manquantes dans .env")

    return GraphDatabase.driver(neo4j_uri, auth=(neo4j_user, neo4j_password))


def compute_age(birthdate: str, on_date: date | None = None) -> int:
    reference = on_date or date.today()
    born = datetime.strptime(birthdate, "%Y-%m-%d").date()
    return reference.year - born.year - (
        (reference.month, reference.day) < (born.month, born.day)
    )


def age_bucket(age: int) -> str:
    if age < 18:
        return "<18"
    if age < 26:
        return "18-25"
    if age < 36:
        return "26-35"
    if age < 46:
        return "36-45"
    if age < 61:
        return "46-60"
    return "60+"


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    radius_km = 6371.0
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(math.radians(lat1))
        * math.cos(math.radians(lat2))
        * math.sin(dlon / 2) ** 2
    )
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return radius_km * c


def get_png_export_path(filename: str) -> Path:
    PNG_EXPORT_DIR.mkdir(parents=True, exist_ok=True)
    return PNG_EXPORT_DIR / filename


def save_vertical_bar_chart(
    labels: list[str],
    values: list[int | float],
    title: str,
    ylabel: str,
    filename: str,
) -> Path:
    output_path = get_png_export_path(filename)

    plt.figure(figsize=(10, 6))
    bars = plt.bar(labels, values, color="#2f80ed")
    plt.title(title)
    plt.ylabel(ylabel)
    plt.xticks(rotation=30, ha="right")
    plt.bar_label(bars, padding=3)
    plt.tight_layout()
    plt.savefig(output_path, dpi=150)
    plt.close()

    return output_path


def save_horizontal_bar_chart(
    labels: list[str],
    values: list[int | float],
    title: str,
    xlabel: str,
    filename: str,
) -> Path:
    output_path = get_png_export_path(filename)

    plt.figure(figsize=(11, 6))
    bars = plt.barh(labels, values, color="#27ae60")
    plt.title(title)
    plt.xlabel(xlabel)
    plt.gca().invert_yaxis()
    plt.bar_label(bars, padding=3)
    plt.tight_layout()
    plt.savefig(output_path, dpi=150)
    plt.close()

    return output_path