"""
PR interface module for interacting with GitHub PRs
"""

import logging
from github import Github, GithubException

logger = logging.getLogger(__name__)

class PRInterface:
    """Interface for interacting with GitHub PRs"""
    
    def __init__(self, config):
        """
        Initialize the PR interface
        
        Args:
            config (Config): Configuration object
        """
        self.config = config
        self.github_token = config.github_token
        self.github_client = None
        
        if self.github_token:
            self.github_client = Github(self.github_token)
            logger.info("GitHub client initialized with token")
        else:
            logger.warning("No GitHub token provided, some features may be limited")
    
    def get_pr(self, repo_url, pr_number):
        """
        Get a PR from GitHub
        
        Args:
            repo_url (str): The repository URL
            pr_number (int): The PR number
            
        Returns:
            github.PullRequest.PullRequest: The PR object
        """
        if not self.github_client:
            raise ValueError("GitHub token is required to access PRs")
        
        # Extract owner and repo from URL
        if 'github.com' in repo_url:
            parts = repo_url.rstrip('/').split('github.com/')
            if len(parts) < 2:
                raise ValueError(f"Invalid GitHub repository URL: {repo_url}")
            
            repo_path = parts[1]
            owner, repo_name = repo_path.split('/')[:2]
        else:
            raise ValueError(f"Invalid GitHub repository URL: {repo_url}")
        
        try:
            repo = self.github_client.get_repo(f"{owner}/{repo_name}")
            pr = repo.get_pull(pr_number)
            
            logger.info(f"Successfully retrieved PR #{pr_number} from {owner}/{repo_name}")
            return pr
        
        except GithubException as e:
            logger.error(f"Error retrieving PR: {str(e)}")
            raise
    
    def post_review(self, pr, review_body, event="COMMENT"):
        """
        Post a review to a PR
        
        Args:
            pr (github.PullRequest.PullRequest): The PR object
            review_body (str): The review body
            event (str): The review event (COMMENT, APPROVE, REQUEST_CHANGES)
            
        Returns:
            github.PullRequestReview.PullRequestReview: The review object
        """
        if not self.github_client:
            logger.warning("No GitHub token provided, cannot post review")
            print(f"Review would be posted to PR with event '{event}':")
            print(review_body)
            return None
        
        try:
            review = pr.create_review(body=review_body, event=event)
            logger.info(f"Successfully posted review to PR #{pr.number}")
            return review
        
        except GithubException as e:
            logger.error(f"Error posting review: {str(e)}")
            raise
    
    def post_comment(self, pr, comment_body):
        """
        Post a comment to a PR
        
        Args:
            pr (github.PullRequest.PullRequest): The PR object
            comment_body (str): The comment body
            
        Returns:
            github.IssueComment.IssueComment: The comment object
        """
        if not self.github_client:
            logger.warning("No GitHub token provided, cannot post comment")
            print(f"Comment would be posted to PR:")
            print(comment_body)
            return None
        
        try:
            comment = pr.create_issue_comment(comment_body)
            logger.info(f"Successfully posted comment to PR #{pr.number}")
            return comment
        
        except GithubException as e:
            logger.error(f"Error posting comment: {str(e)}")
            raise
    
    def post_file_comment(self, pr, file_path, comment_body, line_number=None, position=None):
        """
        Post a comment on a specific file in a PR
        
        Args:
            pr (github.PullRequest.PullRequest): The PR object
            file_path (str): The file path
            comment_body (str): The comment body
            line_number (int, optional): The line number to comment on
            position (int, optional): The position in the diff
            
        Returns:
            github.PullRequestComment.PullRequestComment: The comment object
        """
        if not self.github_client:
            logger.warning("No GitHub token provided, cannot post file comment")
            print(f"File comment would be posted to PR on file {file_path}:")
            print(comment_body)
            return None
        
        try:
            # If position is not provided but line_number is, try to find the position
            if position is None and line_number is not None:
                for file in pr.get_files():
                    if file.filename == file_path:
                        # This is a simplification, in reality mapping line numbers to positions is more complex
                        # and depends on the diff context
                        position = line_number
                        break
            
            if position is not None:
                comment = pr.create_review_comment(
                    body=comment_body,
                    commit_id=pr.head.sha,
                    path=file_path,
                    position=position
                )
                logger.info(f"Successfully posted file comment to PR #{pr.number} on file {file_path}")
                return comment
            else:
                logger.warning(f"Could not determine position for file comment on {file_path}")
                # Fall back to regular comment
                return self.post_comment(pr, f"Comment on {file_path}:\n\n{comment_body}")
        
        except GithubException as e:
            logger.error(f"Error posting file comment: {str(e)}")
            raise