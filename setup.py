"""Setup script for CodeGraph-Pilot."""

from setuptools import find_packages, setup

setup(
    name="codegraph-pilot",
    version="1.0.0",
    description="Lightweight code knowledge graph construction and navigation engine",
    author="CodeGraph-Pilot Team",
    license="MIT",
    python_requires=">=3.8",
    packages=find_packages(),
    entry_points={
        "console_scripts": [
            "codegraph-pilot=codegraph_pilot.cli:main",
        ],
    },
    classifiers=[
        "Development Status :: 4 - Beta",
        "Environment :: Console",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: Software Development :: Libraries :: Python Modules",
        "Topic :: Software Development :: Disassemblers",
    ],
)
