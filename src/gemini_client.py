"""
Gemini AI client for code review
"""

import logging
import google.generativeai as genai
from google.generativeai.types import HarmCategory, HarmBlockThreshold

logger = logging.getLogger(__name__)

class GeminiClient:
    """Client for interacting with Google's Gemini AI API"""
    
    def __init__(self, api_key, model_name="gemini-1.5-pro", temperature=0.2, max_tokens=8192):
        """Initialize the Gemini client with API key and model parameters"""
        self.api_key = api_key
        self.model_name = model_name
        self.temperature = temperature
        self.max_tokens = max_tokens
        
        # Configure the Gemini API
        genai.configure(api_key=self.api_key)
        
        # Set up safety settings - using moderate thresholds for code review
        self.safety_settings = {
            HarmCategory.HARM_CATEGORY_HARASSMENT: HarmBlockThreshold.BLOCK_MEDIUM_AND_ABOVE,
            HarmCategory.HARM_CATEGORY_HATE_SPEECH: HarmBlockThreshold.BLOCK_MEDIUM_AND_ABOVE,
            HarmCategory.HARM_CATEGORY_SEXUALLY_EXPLICIT: HarmBlockThreshold.BLOCK_MEDIUM_AND_ABOVE,
            HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT: HarmBlockThreshold.BLOCK_MEDIUM_AND_ABOVE,
        }
        
        # Initialize the model
        self.model = genai.GenerativeModel(
            model_name=self.model_name,
            generation_config={
                "temperature": self.temperature,
                "max_output_tokens": self.max_tokens,
                "top_p": 0.95,
                "top_k": 40,
            },
            safety_settings=self.safety_settings
        )
        
        logger.info(f"Initialized Gemini AI client with model: {self.model_name}")
    
    def review_code(self, code_diff, file_path=None, context=None):
        """
        Review code changes using Gemini AI
        
        Args:
            code_diff (str): The code diff to review
            file_path (str, optional): The file path for context
            context (str, optional): Additional context about the PR
            
        Returns:
            str: The AI-generated code review
        """
        # Construct the prompt for code review
        file_context = f"File: {file_path}\n" if file_path else ""
        additional_context = f"Context: {context}\n" if context else ""
        
        prompt = f"""
You are an expert code reviewer. Review the following code diff and provide constructive feedback.
Focus on:
1. Potential bugs or errors
2. Code quality and maintainability issues
3. Performance concerns
4. Security vulnerabilities
5. Suggestions for improvement

{file_context}
{additional_context}

Code Diff:
```
{code_diff}
```

Provide your review in markdown format with clear sections for different types of feedback.
Be specific about the line numbers when referring to code.
"""
        
        try:
            logger.debug(f"Sending code review request to Gemini AI for {file_path if file_path else 'code snippet'}")
            response = self.model.generate_content(prompt)
            
            if response.candidates and response.candidates[0].content.parts:
                review_text = response.candidates[0].content.parts[0].text
                logger.debug("Successfully received code review from Gemini AI")
                return review_text
            else:
                logger.warning("Received empty response from Gemini AI")
                return "No review comments generated."
                
        except Exception as e:
            logger.error(f"Error generating code review with Gemini AI: {str(e)}")
            return f"Error generating code review: {str(e)}"
    
    def summarize_pr(self, pr_description, files_changed, diff_stats):
        """
        Generate a summary of the PR using Gemini AI
        
        Args:
            pr_description (str): The PR description
            files_changed (list): List of files changed
            diff_stats (dict): Statistics about the diff
            
        Returns:
            str: The AI-generated PR summary
        """
        files_list = "\n".join([f"- {file}" for file in files_changed])
        stats = "\n".join([f"- {key}: {value}" for key, value in diff_stats.items()])
        
        prompt = f"""
Summarize the following Pull Request:

Description:
{pr_description}

Files Changed:
{files_list}

Statistics:
{stats}

Provide a concise summary of what this PR does, the main changes, and potential impact.
"""
        
        try:
            response = self.model.generate_content(prompt)
            
            if response.candidates and response.candidates[0].content.parts:
                summary = response.candidates[0].content.parts[0].text
                return summary
            else:
                return "No summary generated."
                
        except Exception as e:
            logger.error(f"Error generating PR summary with Gemini AI: {str(e)}")
            return f"Error generating PR summary: {str(e)}"