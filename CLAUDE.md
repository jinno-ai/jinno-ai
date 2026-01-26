# Claude Code Instructions for jinno-ai Repository

## Repository Context
Personal AI engineering repository with focus on LLM applications, RAG systems, and CLI tools for GitHub management.

## Key Commands

### Dependency Management
```bash
pip install -r requirements.txt
```

### Running Scripts
```bash
# Clone all repos from organization
python clone_all_repos.py

# Add repos to VSCode workspace
python add_repos_to_workspace.py
```

## Code Conventions

### Python Style
- Use f-strings for string formatting
- Prefer dataclasses for structured data
- Use pathlib for file operations
- Implement proper error handling with try/except

### CLI Design
- Use argparse for command-line interfaces
- Include --help documentation
- Implement --dry-run for testing
- Provide progress feedback for long operations

### API Integration
- Store credentials in environment variables
- Implement proper rate limiting
- Use retry logic for network operations
- Log API interactions for debugging

## Testing Approach

### Manual Testing
- Test CLI tools with --dry-run first
- Verify file operations before destructive actions
- Check API limits and quotas

### Code Review Checklist
- Error handling covers edge cases
- File paths are cross-platform compatible
- API keys are not hardcoded
- Dependencies are minimal and well-justified

## Project-Specific Notes

### GitHub API Usage
- Respect rate limits (60 requests/hour unauthenticated)
- Use authentication for higher limits
- Handle pagination for large result sets
- Cache results when appropriate

### File Operations
- Check if files/directories exist before operations
- Use atomic operations when possible
- Clean up temporary files
- Handle permission errors gracefully

## Development Workflow

1. Make changes to scripts
2. Test with --dry-run if available
3. Run full test with safe data
4. Update requirements.txt if dependencies change
5. Update README.md with new features
6. Commit with descriptive message