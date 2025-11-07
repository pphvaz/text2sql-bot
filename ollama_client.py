import requests
import json
from typing import Dict, Any, Optional

class OllamaClient:
    def __init__(self, model: str = "qwen3:1.7b", base_url: str = "http://localhost:11434"):
        self.model = model
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
    
    def generate(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        """Generate response from Ollama"""
        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False
        }
        
        if system_prompt:
            payload["system"] = system_prompt
        
        try:
            response = requests.post(f"{self.api_url}/generate", json=payload)
            response.raise_for_status()
            return response.json()["response"]
        except requests.exceptions.RequestException as e:
            raise Exception(f"Failed to communicate with Ollama: {e}")
    
    def get_schema_info(self) -> str:
        """Get database schema information for context"""
        return """
        Database Schema:
        - Table: users
          - id (INTEGER PRIMARY KEY)
          - name (TEXT)
          - age (INTEGER)
        
        - Table: orders
          - id (INTEGER PRIMARY KEY)
          - user_id (INTEGER, FOREIGN KEY to users.id)
          - product (TEXT)
        
        Sample data:
        - Users: Pedro (28), Ana (32), Carlos (40)
        - Orders: Pedro has Livro and Notebook, Ana has Celular, Carlos has Cadeira
        """
    
    def text_to_sql(self, user_query: str) -> str:
        """Convert natural language query to SQL"""
        system_prompt = f"""
        You are a SQL expert. Convert natural language queries to SQLite SQL statements.

        {self.get_schema_info()}

        Rules:
        1. Only return the SQL query, no explanations
        2. Use SQLite syntax
        3. Be precise and accurate
        4. Use proper JOINs when needed
        5. Return only valid SQL that can be executed directly"""

        prompt = f"Convert this query to SQL: {user_query}"
        
        try:
            sql_query = self.generate(prompt, system_prompt)
            # Clean up the response to extract just the SQL
            sql_query = sql_query.strip()
            
            # Remove thinking process if present
            if "<think>" in sql_query:
                # Extract everything after the last </think>
                parts = sql_query.split("</think>")
                if len(parts) > 1:
                    sql_query = parts[-1].strip()
            
            # Remove markdown code blocks
            if sql_query.startswith("```sql"):
                sql_query = sql_query[6:]
            if sql_query.endswith("```"):
                sql_query = sql_query[:-3]
            
            # Clean up any remaining whitespace and newlines
            sql_query = sql_query.strip()
            
            return sql_query
        except Exception as e:
            raise Exception(f"Failed to generate SQL: {e}")
    
    def summarize_results(self, query: str, results: list, sql: str) -> str:
        """Summarize query results in natural language"""
        system_prompt = """You are a helpful assistant that summarizes database query results in natural language. 
        Be concise, clear, and provide insights when relevant."""
        
        prompt = f"""
        Query: {query}
        SQL: {sql}
        Results: {results}
        
        Please provide a natural language summary of these results.
        """
        
        try:
            summary = self.generate(prompt, system_prompt)
            
            # Remove thinking process if present
            if "<think>" in summary:
                # Extract everything after the last </think>
                parts = summary.split("</think>")
                if len(parts) > 1:
                    summary = parts[-1].strip()
            
            return summary
        except Exception as e:
            return f"Results: {len(results)} rows returned. Raw data: {results}"
