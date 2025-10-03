# Code Review Agent

An AI-powered code review tool that uses Google's Gemini AI to analyze pull requests and provide insightful feedback.

## Features

- Analyze code changes in GitHub Pull Requests
- Review local diff files
- Generate detailed code reviews with Gemini AI
- Post reviews directly to GitHub PRs (optional)
- Identify potential bugs, code quality issues, and security vulnerabilities

## Requirements

- Python 3.8+
- Gemini AI API key

## Installation

1. Clone this repository:
   ```
   git clone <repository-url>
   cd code-reviewer
   ```

2. Install dependencies:
   ```
   pip install -r requirements.txt
   ```

3. Create a `.env` file based on the provided `.env.sample`:
   ```
   cp .env.sample .env
   ```

4. Add your Gemini AI API key to the `.env` file:
   ```
   GEMINI_API_KEY=your_gemini_api_key_here
   ```

## Usage

### Reviewing a GitHub Pull Request

To review a GitHub PR, you need to provide the repository URL and PR number:

```
python code_reviewer.py --repo https://github.com/username/repo --pr 123
```

If you want to post the review to GitHub, you'll need to add a GitHub token to your `.env` file:

```
GITHUB_TOKEN=your_github_token_here
```

### Reviewing a Local Diff File

To review a local diff file:

```
python code_reviewer.py --diff-file path/to/diff.patch
```

### Additional Options

- `--config`: Path to configuration file (default: `.env`)
- `--verbose`: Enable verbose output

## Configuration

You can customize the behavior of the Code Review Agent by modifying the following settings in your `.env` file:

- `GEMINI_API_KEY`: Your Gemini AI API key (required)
- `GEMINI_MODEL`: The Gemini model to use (default: `gemini-1.5-pro`)
- `GITHUB_TOKEN`: GitHub token for posting reviews (optional)
- `GITHUB_USERNAME`: Your GitHub username (optional)
- `MAX_FILES_PER_REVIEW`: Maximum number of files to review (default: 10)
- `MAX_LINES_PER_FILE`: Maximum number of lines per file to review (default: 500)
- `REVIEW_COMMENT_PREFIX`: Prefix for review comments (default: 🤖 AI Review: )
- `TEMPERATURE`: Temperature setting for Gemini AI (default: 0.2)
- `MAX_TOKENS`: Maximum tokens for Gemini AI responses (default: 8192)

## Example Output

When reviewing a PR or diff file, the Code Review Agent will provide feedback like:

```
===== AI REVIEW RESULTS =====

File: src/main.py
## Code Review

### Potential Issues
- Line 45: The function `process_data` doesn't handle empty input, which could lead to errors.
- Line 78-82: This loop has O(n²) complexity and could be optimized.

### Suggestions
- Consider adding input validation at the beginning of the `process_data` function.
- The error handling could be improved by using more specific exception types.

### Security Concerns
- Line 120: The SQL query is vulnerable to SQL injection. Use parameterized queries instead.
```

## Limitations

- The tool currently supports GitHub for PR integration. Other platforms may be added in the future.
- Very large diffs (>1000 lines per file) are skipped to avoid overwhelming the AI model.
- Binary files are not reviewed.

## License

[MIT License](LICENSE)