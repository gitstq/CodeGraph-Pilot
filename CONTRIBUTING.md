# Contributing to CodeGraph-Pilot 🤝

Thank you for your interest in contributing to CodeGraph-Pilot! This document provides guidelines for contributing.

## Getting Started

### Prerequisites
- Python 3.9 or higher
- Git

### Setup
```bash
git clone https://github.com/gitstq/CodeGraph-Pilot.git
cd CodeGraph-Pilot
pip install -e .
```

### Running Tests
```bash
python -m unittest discover -s tests -v
```

## Contribution Guidelines

### Reporting Issues
- Use GitHub Issues to report bugs or request features
- Include a clear description and steps to reproduce
- Attach relevant logs or screenshots if applicable

### Submitting Pull Requests
1. Fork the repository
2. Create a feature branch: `git checkout -b feat/your-feature`
3. Make your changes and write tests
4. Ensure all tests pass: `python -m unittest discover -s tests -v`
5. Commit with conventional messages (see below)
6. Push and open a Pull Request

### Commit Message Convention
We follow the Angular commit convention:

| Type | Description |
|------|-------------|
| `feat:` | New feature |
| `fix:` | Bug fix |
| `docs:` | Documentation update |
| `refactor:` | Code refactoring |
| `test:` | Test addition or modification |
| `chore:` | Build process or auxiliary tool changes |

Example: `feat: add Ruby language parser support`

### Code Style
- Follow PEP 8 guidelines
- Add docstrings to all public functions and classes
- Use type hints on all function signatures
- Keep functions focused and small

## License
By contributing, you agree that your contributions will be licensed under the MIT License.
