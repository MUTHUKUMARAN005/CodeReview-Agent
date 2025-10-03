"""
Diff parser module for extracting code changes from PRs
"""

import os
import logging
import unidiff
from git import Repo
from github import Github

logger = logging.getLogger(__name__)

class DiffParser:
    """Parser for extracting code changes from diffs"""
    
    def __init__(self):
        """Initialize the diff parser"""
        logger.debug("Initializing diff parser")
    
    def parse_diff_file(self, diff_file_path):
        """
        Parse a diff file and extract code changes
        
        Args:
            diff_file_path (str): Path to the diff file
            
        Returns:
            list: List of parsed file diffs
        """
        try:
            with open(diff_file_path, 'r', encoding='utf-8') as f:
                diff_content = f.read()
            
            return self.parse_diff_content(diff_content)
            
        except Exception as e:
            logger.error(f"Error parsing diff file {diff_file_path}: {str(e)}")
            raise
    
    def parse_diff_content(self, diff_content):
        """
        Parse diff content and extract code changes
        
        Args:
            diff_content (str): The diff content as a string
            
        Returns:
            list: List of parsed file diffs
        """
        try:
            patch_set = unidiff.PatchSet.from_string(diff_content)
            
            parsed_files = []
            for patched_file in patch_set:
                file_path = patched_file.path
                
                # Skip binary files
                if patched_file.is_binary_file:
                    logger.info(f"Skipping binary file: {file_path}")
                    continue
                
                # Skip files that are too large
                if len(patched_file) > 1000:
                    logger.warning(f"File {file_path} has too many changes (>1000 hunks), skipping")
                    continue
                
                hunks = []
                for hunk in patched_file:
                    hunk_data = {
                        'source_start': hunk.source_start,
                        'source_length': hunk.source_length,
                        'target_start': hunk.target_start,
                        'target_length': hunk.target_length,
                        'section_header': hunk.section_header,
                        'added_lines': [(line.target_line_no, line.value) for line in hunk if line.is_added],
                        'removed_lines': [(line.source_line_no, line.value) for line in hunk if line.is_removed],
                        'context_lines': [(line.target_line_no, line.value) for line in hunk if line.is_context]
                    }
                    hunks.append(hunk_data)
                
                file_diff = {
                    'file_path': file_path,
                    'is_new_file': patched_file.is_added_file,
                    'is_deleted_file': patched_file.is_removed_file,
                    'hunks': hunks,
                    'stats': {
                        'added_lines': sum(1 for _ in patched_file.added),
                        'removed_lines': sum(1 for _ in patched_file.removed)
                    }
                }
                
                parsed_files.append(file_diff)
            
            logger.info(f"Successfully parsed diff with {len(parsed_files)} files")
            return parsed_files
            
        except Exception as e:
            logger.error(f"Error parsing diff content: {str(e)}")
            raise
    
    def get_pr_diff(self, repo_url, pr_number, github_token=None):
        """
        Get the diff for a PR from GitHub
        
        Args:
            repo_url (str): The repository URL
            pr_number (int): The PR number
            github_token (str, optional): GitHub token for authentication
            
        Returns:
            str: The diff content
        """
        try:
            # Extract owner and repo from URL
            if 'github.com' in repo_url:
                parts = repo_url.rstrip('/').split('github.com/')
                if len(parts) < 2:
                    raise ValueError(f"Invalid GitHub repository URL: {repo_url}")
                
                repo_path = parts[1]
                owner, repo_name = repo_path.split('/')[:2]
            else:
                # Assume it's a local path
                local_repo = Repo(repo_url)
                remote_url = local_repo.remotes.origin.url
                
                if 'github.com' in remote_url:
                    parts = remote_url.rstrip('/').split('github.com/')
                    if len(parts) < 2:
                        raise ValueError(f"Invalid GitHub repository URL in remote: {remote_url}")
                    
                    repo_path = parts[1]
                    if repo_path.endswith('.git'):
                        repo_path = repo_path[:-4]
                    
                    owner, repo_name = repo_path.split('/')[:2]
                else:
                    raise ValueError(f"Repository is not a GitHub repository: {remote_url}")
            
            # Initialize GitHub client
            g = Github(github_token) if github_token else Github()
            
            # Get repository and PR
            repo = g.get_repo(f"{owner}/{repo_name}")
            pr = repo.get_pull(pr_number)
            
            # Get diff
            diff_content = pr.get_files()
            
            # Convert to unified diff format
            unified_diff = ""
            for file in diff_content:
                unified_diff += f"diff --git a/{file.filename} b/{file.filename}\n"
                if file.status == "added":
                    unified_diff += f"new file mode 100644\n"
                elif file.status == "removed":
                    unified_diff += f"deleted file mode 100644\n"
                
                unified_diff += f"--- a/{file.filename}\n"
                unified_diff += f"+++ b/{file.filename}\n"
                
                # Add patch content
                if file.patch:
                    unified_diff += file.patch + "\n"
            
            logger.info(f"Successfully retrieved diff for PR #{pr_number} in {owner}/{repo_name}")
            return unified_diff
            
        except Exception as e:
            logger.error(f"Error getting PR diff: {str(e)}")
            raise
    
    def get_diff_stats(self, parsed_files):
        """
        Get statistics for a diff
        
        Args:
            parsed_files (list): List of parsed file diffs
            
        Returns:
            dict: Statistics about the diff
        """
        total_files = len(parsed_files)
        total_added = sum(file['stats']['added_lines'] for file in parsed_files)
        total_removed = sum(file['stats']['removed_lines'] for file in parsed_files)
        
        file_types = {}
        for file in parsed_files:
            file_ext = os.path.splitext(file['file_path'])[1]
            if file_ext:
                file_ext = file_ext[1:]  # Remove the dot
            else:
                file_ext = 'no_extension'
            
            if file_ext in file_types:
                file_types[file_ext] += 1
            else:
                file_types[file_ext] = 1
        
        return {
            'files_changed': total_files,
            'lines_added': total_added,
            'lines_removed': total_removed,
            'file_types': file_types
        }