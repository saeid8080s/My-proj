"""Setup configuration for CSP Solver Framework."""

from setuptools import setup, find_packages

setup(
    name="csp-solver",
    version="1.0.0",
    description="CSP (Constraint Satisfaction Problem) Solver Framework with backtracking and advanced heuristics",
    author="CSP Solver Team",
    packages=find_packages(),
    python_requires=">=3.7",
    install_requires=[],
    extras_require={
        "dev": [
            "pytest>=6.0",
            "pytest-cov>=2.10",
            "black>=21.0",
            "flake8>=3.9",
            "mypy>=0.910",
        ],
    },
)
