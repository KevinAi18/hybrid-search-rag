# Contributing to Hybrid Search RAG

Thank you for your interest in contributing to **Hybrid Search RAG**! We welcome and appreciate contributions from the community to help make this project better.

Please take a moment to review this document to understand the contribution workflow.

## Maintainer

This repository is maintained by **KevinAi18**. For questions, bug reports, or feature discussions, please open a GitHub Issue or reach out directly to the maintainer.

## How to Contribute

### 1. Reporting Bugs
If you find a bug, please check the existing issues to see if it has already been reported. If not, open a new issue and include:
- A clear, descriptive title.
- Steps to reproduce the issue.
- Expected vs. actual behavior.
- Details about your environment (OS, Python version, dependency versions).

### 2. Suggesting Enhancements
If you have an idea to improve the retrieval accuracy, pipeline performance, or user interface, we'd love to hear it. Please open an issue describing:
- The enhancement you propose.
- Why this enhancement is useful.
- Any implementation ideas or references.

### 3. Submitting Code Changes
To make a contribution:
1. **Fork the Repository**: Create your own fork of the repo under your GitHub account.
2. **Clone the Fork**: Clone it locally.
3. **Create a Branch**: Create a feature branch for your edits (e.g., `feat/improve-rrf-k` or `fix/elasticsearch-connection`).
4. **Develop & Test**: Keep your changes focused. Add new test cases or verify changes using the benchmark tool (`benchmark.py`).
5. **Commit & Push**: Make clean, descriptive commits conforming to Conventional Commits style (e.g., `feat: ...`, `fix: ...`).
6. **Create a Pull Request**: Submit a PR to our `main` branch. Provide a clear explanation of your changes.

## Development Setup

For local development setup, refer to the [README.md](README.md) file.
- Use Python 3.12+ for development.
- Copy `.env.example` to `.env` and configure your API keys or database URLs.
- Test changes using docker-compose:
  ```bash
  docker-compose up --build
  ```

## Code Style Guide
- Follow PEP 8 guidelines for Python code.
- Write clear comments and docstrings.
- Ensure that the application runs successfully in both `local` and `cloud` mode where applicable.

---
*Thank you for helping improve Hybrid Search RAG!*
