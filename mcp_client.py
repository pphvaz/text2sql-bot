#!/usr/bin/env python3
"""
MCP Client for Text2SQL
Communicates with MCP server and integrates with Ollama for AI capabilities.
"""

import asyncio
import json
import subprocess
import requests
from typing import Dict, Any, List, Optional
from mcp.client.session import ClientSession
from mcp.client.stdio import stdio_client, StdioServerParameters

class MCPText2SQLClient:
    def __init__(self, model: str = "qwen3:1.7b", base_url: str = "http://localhost:11434"):
        self.model = model
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.session: Optional[ClientSession] = None
    
    async def connect(self):
        """Connect to the MCP server"""
        try:
            # Start the MCP server as a subprocess
            server_process = subprocess.Popen(
                ["python", "mcp_server.py"],
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE
            )
            
            # Create MCP client connection
            server_params = StdioServerParameters(
                command="python",
                args=["mcp_server.py"],
                env={}
            )
            
            async with stdio_client(server_params) as (read, write):
                self.session = ClientSession(read, write)
                await self.session.initialize(
                    server_name="text2sql-mcp-client",
                    server_version="1.0.0",
                    capabilities=self.session.get_capabilities()
                )
                print("✅ Connected to MCP server")
                
        except Exception as e:
            print(f"❌ Failed to connect to MCP server: {e}")
            raise
    
    async def disconnect(self):
        """Disconnect from the MCP server"""
        if self.session:
            await self.session.close()
            self.session = None
    
    def call_ollama(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        """Call Ollama API directly"""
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
    
    async def get_schema(self) -> str:
        """Get database schema using MCP"""
        if not self.session:
            raise Exception("Not connected to MCP server")
        
        try:
            result = await self.session.call_tool("get_database_schema", {})
            return result.content[0].text
        except Exception as e:
            raise Exception(f"Failed to get schema: {e}")
    
    async def text_to_sql(self, user_query: str) -> str:
        """Convert natural language to SQL using MCP + Ollama"""
        if not self.session:
            raise Exception("Not connected to MCP server")
        
        try:
            # First, get schema context
            schema = await self.get_schema()
            
            # Use Ollama to generate SQL
            system_prompt = f"""You are a SQL expert. Convert natural language queries to SQLite SQL statements.

Database Schema:
{schema}

Rules:
1. Only return the SQL query, no explanations
2. Use SQLite syntax
3. Be precise and accurate
4. Use proper JOINs when needed
5. Return only valid SQL that can be executed directly"""

            prompt = f"Convert this query to SQL: {user_query}"
            
            sql_query = self.call_ollama(prompt, system_prompt)
            
            # Clean up the response
            sql_query = sql_query.strip()
            if "<think>" in sql_query:
                parts = sql_query.split("</think>")
                if len(parts) > 1:
                    sql_query = parts[-1].strip()
            
            if sql_query.startswith("```sql"):
                sql_query = sql_query[6:]
            if sql_query.endswith("```"):
                sql_query = sql_query[:-3]
            
            return sql_query.strip()
            
        except Exception as e:
            raise Exception(f"Failed to generate SQL: {e}")
    
    async def execute_query(self, sql: str) -> List[Dict[str, Any]]:
        """Execute SQL query using MCP"""
        if not self.session:
            raise Exception("Not connected to MCP server")
        
        try:
            result = await self.session.call_tool("execute_sql_query", {"sql": sql})
            result_text = result.content[0].text
            
            # Parse the results from the response
            if "Results:" in result_text:
                results_str = result_text.split("Results:")[1].strip()
                return json.loads(results_str)
            else:
                return [{"message": result_text}]
                
        except Exception as e:
            raise Exception(f"Failed to execute query: {e}")
    
    async def summarize_results(self, query: str, results: List[Dict[str, Any]], sql: str) -> str:
        """Summarize results using MCP + Ollama"""
        if not self.session:
            raise Exception("Not connected to MCP server")
        
        try:
            # Use Ollama for summarization
            system_prompt = """You are a helpful assistant that summarizes database query results in natural language. 
            Be concise, clear, and provide insights when relevant."""
            
            prompt = f"""
            Query: {query}
            SQL: {sql}
            Results: {results}
            
            Please provide a natural language summary of these results.
            """
            
            summary = self.call_ollama(prompt, system_prompt)
            
            # Clean up thinking process
            if "<think>" in summary:
                parts = summary.split("</think>")
                if len(parts) > 1:
                    summary = parts[-1].strip()
            
            return summary
            
        except Exception as e:
            return f"Results: {len(results)} rows returned. Raw data: {results}"
    
    async def process_query(self, user_query: str) -> Dict[str, Any]:
        """Process a complete query using MCP tools"""
        try:
            print("🤖 Converting query to SQL...")
            sql_query = await self.text_to_sql(user_query)
            print(f"📝 Generated SQL: {sql_query}")
            
            print("⚡ Executing query...")
            results = await self.execute_query(sql_query)
            
            print("📊 Summarizing results...")
            summary = await self.summarize_results(user_query, results, sql_query)
            
            return {
                "original_query": user_query,
                "sql_query": sql_query,
                "results": results,
                "summary": summary,
                "success": True
            }
            
        except Exception as e:
            return {
                "original_query": user_query,
                "error": str(e),
                "success": False
            }

# Example usage
async def main():
    """Example of using the MCP client"""
    client = MCPText2SQLClient()
    
    try:
        await client.connect()
        
        # Test a query
        result = await client.process_query("Show me all users")
        
        if result["success"]:
            print(f"SQL: {result['sql_query']}")
            print(f"Results: {result['results']}")
            print(f"Summary: {result['summary']}")
        else:
            print(f"Error: {result['error']}")
            
    finally:
        await client.disconnect()

if __name__ == "__main__":
    asyncio.run(main())
