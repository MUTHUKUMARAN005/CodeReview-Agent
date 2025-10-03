"""
Main code reviewer module
"""

import os
import logging
from colorama import Fore, Style, init

# Initialize colorama
init()

logger = logging.getLogger(__name__)

class CodeReviewer:
    """Main code reviewer class that orchestrates the review process"""
    
    def __init__(self, gemini_client, diff_parser, pr_interface):
        """
        Initialize the code reviewer
        
        Args:
            gemini_client (GeminiClient): The Gemini AI client
            diff_parser (DiffParser): The diff parser
            pr_interface (PRInterface): The PR interface
        """
        self.gemini_client = gemini_client
        self.diff_parser = diff_parser
        self.pr_interface = pr_interface
        
        logger.info("Code reviewer initialized")
    
    def review_pr(self, repo_url, pr_number):
        """
        Review a PR
        
        Args:
            repo_url (str): The repository URL
            pr_number (int): The PR number
        """
        try:
            # Get PR diff
            logger.info(f"Getting diff for PR #{pr_number} in {repo_url}")
            diff_content = self.diff_parser.get_pr_diff(
                repo_url, 
                pr_number, 
                github_token=self.pr_interface.github_token
            )
            
            # Parse diff
            parsed_files = self.diff_parser.parse_diff_content(diff_content)
            
            # Get PR from GitHub if token is available
            pr = None
            if self.pr_interface.github_token:
                pr = self.pr_interface.get_pr(repo_url, pr_number)
            
            # Review each file
            reviews = self._review_files(parsed_files)
            
            # Generate summary
            if pr:
                diff_stats = self.diff_parser.get_diff_stats(parsed_files)
                files_changed = [file['file_path'] for file in parsed_files]
                summary = self.gemini_client.summarize_pr(pr.body, files_changed, diff_stats)
                
                # Post summary as a comment
                self.pr_interface.post_comment(pr, f"## AI Review Summary\n\n{summary}")
            
            # Post reviews
            if pr:
                for file_path, review in reviews.items():
                    comment = f"## AI Review for `{file_path}`\n\n{review}"
                    self.pr_interface.post_comment(pr, comment)
                
                logger.info(f"Successfully posted reviews for PR #{pr_number}")
            else:
                # Print reviews to console
                print(f"\n{Fore.CYAN}===== AI REVIEW RESULTS ====={Style.RESET_ALL}\n")
                for file_path, review in reviews.items():
                    print(f"{Fore.GREEN}File: {file_path}{Style.RESET_ALL}")
                    print(f"{review}\n")
                
                logger.info("Successfully generated reviews (printed to console)")
            
            return reviews
            
        except Exception as e:
            logger.error(f"Error reviewing PR: {str(e)}")
            raise
    
    def review_diff_file(self, diff_file_path):
        """
        Review a diff file
        
        Args:
            diff_file_path (str): Path to the diff file
        """
        try:
            # Parse diff
            parsed_files = self.diff_parser.parse_diff_file(diff_file_path)
            
            # Review each file
            reviews = self._review_files(parsed_files)
            
            # Print reviews to console
            print(f"\n{Fore.CYAN}===== AI REVIEW RESULTS ====={Style.RESET_ALL}\n")
            for file_path, review in reviews.items():
                print(f"{Fore.GREEN}File: {file_path}{Style.RESET_ALL}")
                print(f"{review}\n")
            
            logger.info("Successfully generated reviews (printed to console)")
            
            return reviews
            
        except Exception as e:
            logger.error(f"Error reviewing diff file: {str(e)}")
            raise
    
    def _review_files(self, parsed_files):
        """
        Review parsed files
        
        Args:
            parsed_files (list): List of parsed file diffs
            
        Returns:
            dict: Dictionary of file paths to reviews
        """
        reviews = {}
        
        for file_diff in parsed_files:
            file_path = file_diff['file_path']
            
            # Skip files that are deleted
            if file_diff['is_deleted_file']:
                logger.info(f"Skipping deleted file: {file_path}")
                continue
            
            # Skip files that are too large
            if file_diff['stats']['added_lines'] + file_diff['stats']['removed_lines'] > 1000:
                logger.warning(f"File {file_path} has too many changes (>1000 lines), skipping")
                continue
            
            # Generate diff content for review
            diff_content = self._generate_diff_content(file_diff)
            
            # Skip empty diffs
            if not diff_content.strip():
                logger.info(f"Skipping file with empty diff: {file_path}")
                continue
            
            # Review the file
            logger.info(f"Reviewing file: {file_path}")
            review = self.gemini_client.review_code(diff_content, file_path)
            
            reviews[file_path] = review
        
        return reviews
    
    def _generate_diff_content(self, file_diff):
        """
        Generate diff content for a file
        
        Args:
            file_diff (dict): Parsed file diff
            
        Returns:
            str: Diff content for the file
        """
        file_path = file_diff['file_path']
        is_new_file = file_diff['is_new_file']
        is_deleted_file = file_diff['is_deleted_file']
        
        diff_lines = []
        
        # Add file header
        if is_new_file:
            diff_lines.append(f"diff --git a/{file_path} b/{file_path}")
            diff_lines.append("new file mode 100644")
            diff_lines.append(f"--- /dev/null")
            diff_lines.append(f"+++ b/{file_path}")
        elif is_deleted_file:
            diff_lines.append(f"diff --git a/{file_path} b/{file_path}")
            diff_lines.append("deleted file mode 100644")
            diff_lines.append(f"--- a/{file_path}")
            diff_lines.append(f"+++ /dev/null")
        else:
            diff_lines.append(f"diff --git a/{file_path} b/{file_path}")
            diff_lines.append(f"--- a/{file_path}")
            diff_lines.append(f"+++ b/{file_path}")
        
        # Add hunks
        for hunk in file_diff['hunks']:
            # Add hunk header
            header = f"@@ -{hunk['source_start']},{hunk['source_length']} +{hunk['target_start']},{hunk['target_length']} @@"
            if hunk['section_header']:
                header += f" {hunk['section_header']}"
            diff_lines.append(header)
            
            # Combine all lines and sort by line number
            all_lines = []
            
            # Add removed lines
            for line_no, value in hunk['removed_lines']:
                all_lines.append((line_no, '-', value))
            
            # Add added lines
            for line_no, value in hunk['added_lines']:
                all_lines.append((line_no, '+', value))
            
            # Add context lines
            for line_no, value in hunk['context_lines']:
                all_lines.append((line_no, ' ', value))
            
            # Sort by line number
            all_lines.sort(key=lambda x: x[0] if x[1] != '-' else -x[0])
            
            # Add lines to diff
            for _, prefix, value in all_lines:
                diff_lines.append(f"{prefix}{value}")
        
        return '\n'.join(diff_lines)