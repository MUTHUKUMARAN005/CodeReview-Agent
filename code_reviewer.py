#!/usr/bin/env python3
"""
Code Review Agent - A tool that uses Gemini AI to review code in Pull Requests
"""

import os
import sys
import argparse
import logging
from dotenv import load_dotenv

from src.config import Config
from src.gemini_client import GeminiClient
from src.diff_parser import DiffParser
from src.pr_interface import PRInterface
from src.reviewer import CodeReviewer

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[logging.StreamHandler()]
)
logger = logging.getLogger("CodeReviewer")

def parse_arguments():
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(description='AI-powered Code Review Agent using Gemini')
    
    parser.add_argument('--repo', type=str, help='Repository path or URL')
    parser.add_argument('--pr', type=int, help='Pull Request number to review')
    parser.add_argument('--diff-file', type=str, help='Path to diff file (alternative to PR)')
    parser.add_argument('--config', type=str, default='.env', help='Path to configuration file')
    parser.add_argument('--verbose', '-v', action='store_true', help='Enable verbose output')
    
    return parser.parse_args()

def main():
    """Main entry point for the application."""
    args = parse_arguments()
    
    # Set logging level based on verbose flag
    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)
    
    # Load environment variables
    load_dotenv(args.config)
    
    # Check for Gemini API key
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        logger.error("GEMINI_API_KEY not found in environment variables or .env file")
        sys.exit(1)
    
    # Initialize components
    config = Config()
    gemini_client = GeminiClient(api_key)
    diff_parser = DiffParser()
    pr_interface = PRInterface(config)
    
    # Create the code reviewer
    reviewer = CodeReviewer(gemini_client, diff_parser, pr_interface)
    
    # Process based on input type
    if args.pr and args.repo:
        logger.info(f"Reviewing PR #{args.pr} in repository {args.repo}")
        reviewer.review_pr(args.repo, args.pr)
    elif args.diff_file:
        logger.info(f"Reviewing diff file: {args.diff_file}")
        reviewer.review_diff_file(args.diff_file)
    else:
        logger.error("Either --repo and --pr or --diff-file must be provided")
        sys.exit(1)
    
    logger.info("Code review completed successfully")

if __name__ == "__main__":
    main()