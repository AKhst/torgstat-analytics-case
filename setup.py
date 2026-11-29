"""Packaging metadata for the local torgstat Python package."""
from setuptools import setup, find_packages

setup(
    name="torgstat",
    version="0.1",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    install_requires=[
        "sqlalchemy",
        "python-dotenv",
        "psycopg2-binary",
        "pandas",
    ],
    extras_require={
        "agent": [
            "google-genai>=1.0,<2.0",
            "httpx[socks]>=0.28.1,<0.29",
        ],
    },
)
