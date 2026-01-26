# AI Agent Instructions for jinno-ai Repository

## Repository Overview
This is a personal repository for AI engineering projects, focusing on LLM applications, RAG systems, and multi-agent frameworks.

## Agent Behavior Guidelines

### Code Style
- Follow Python PEP 8 standards
- Use type hints for function signatures
- Include docstrings for classes and complex functions
- Prefer modern Python (3.10+) features

### Project Structure
- Keep scripts modular and self-contained
- Use requirements.txt for Python dependencies
- Separate concerns: data processing, API logic, UI components

### Testing Philosophy
- Write testable code with clear inputs/outputs
- Include example usage in docstrings
- Test edge cases and error handling
- Use descriptive test names

### AI/ML Specific Guidelines
- Document model parameters and hyperparameters
- Log training runs and experiments
- Separate model logic from application logic
- Include environment variable configuration for API keys

### Git Conventions
- Use conventional commit messages
- Keep commits atomic and focused
- Test before committing
- Update documentation with code changes

### Special Considerations
- This repo contains CLI tools for GitHub repository management
- Some scripts interact with external APIs (GitHub, etc.)
- Respect rate limits and implement proper error handling
- Include dry-run modes for destructive operations