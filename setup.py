"""
mail2sheets - Setup configuration for package distribution
"""
from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="mail2sheets",
    version="1.0.0",
    author="Your Name",
    description="Sync Outlook emails from macOS Mail app to Google Sheets",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/mail2sheets",
    py_modules=["main", "mail_reader", "sheets_writer", "config"],
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: End Users/Desktop",
        "Topic :: Communications :: Email",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.7",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Operating System :: MacOS :: MacOS X",
    ],
    python_requires=">=3.7",
    install_requires=[
        "gspread>=6.0.0",
        "google-auth>=2.23.4",
        "google-auth-oauthlib>=1.1.0",
        "google-auth-httplib2>=0.1.1",
        "python-dotenv>=1.0.0",
    ],
    entry_points={
        "console_scripts": [
            "mail2sheets=main:main",
        ],
    },
)
