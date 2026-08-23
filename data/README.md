# Data Directory

This directory is reserved for generated data files during development:

- FAISS session index exports (for debugging)
- Sample page context JSON files (for testing)
- Embedding cache files

**These files are excluded from version control via `.gitignore`.**

To regenerate any data, use the scripts in the `scripts/` directory or simply run the application — session data is created automatically as you browse.
