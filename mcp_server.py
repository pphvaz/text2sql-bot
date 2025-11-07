#!/usr/bin/env python3
"""
MCP Server for Text2SQL
Provides database tools and SQL generation capabilities through MCP protocol.
"""

import asyncio
import json
import sqlite3
from typing import Any, Dict, List, Optional
from mcp.server import Server
from mcp.server.models import InitializationOptions
from mcp.server.stdio import stdio_server
from mcp.types import (
    CallToolRequest,
    CallToolResult,
    ListToolsRequest,
    ListToolsResult,
    Tool,
    TextContent,
    ImageContent,
    EmbeddedResource,
    LoggingLevel,
    Message,
    MessageLevel,
    Resource,
    TextContent,
    Tool,
    ToolResult,
    CallToolRequest,
    CallToolResult,
    ListToolsRequest,
    ListToolsResult,
)

# Initialize MCP server
server = Server("text2sql-mcp-server")

class DatabaseManager:
    def __init__(self, db_path: str = "database.db"):
        self.db_path = db_path
    
    def execute_query(self, sql: str) -> List[Dict[str, Any]]:
        """Execute SQL query and return results"""
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            cursor.execute(sql)
            
            if sql.strip().upper().startswith('SELECT'):
                rows = cursor.fetchall()
                results = []
                for row in rows:
                    results.append(dict(row))
                return results
            else:
                conn.commit()
                return [{"affected_rows": cursor.rowcount}]
                
        except sqlite3.Error as e:
            raise Exception(f"Database error: {e}")
        finally:
            if conn:
                conn.close()
    
    def get_schema(self) -> str:
        """Get database schema information"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
            tables = cursor.fetchall()
            
            schema_info = []
            for table in tables:
                table_name = table[0]
                cursor.execute(f"PRAGMA table_info({table_name})")
                columns = cursor.fetchall()
                
                table_info = f"Table: {table_name}\n"
                for col in columns:
                    col_name, col_type, not_null, default_val, pk = col[1:6]
                    pk_str = " PRIMARY KEY" if pk else ""
                    not_null_str = " NOT NULL" if not_null else ""
                    table_info += f"  - {col_name} ({col_type}){pk_str}{not_null_str}\n"
                
                schema_info.append(table_info)
            
            conn.close()
            return "\n".join(schema_info)
            
        except sqlite3.Error as e:
            return f"Error getting schema: {e}"

# Initialize database manager
db_manager = DatabaseManager()

@server.list_tools()
async def handle_list_tools() -> ListToolsResult:
    """List available tools"""
    return ListToolsResult(
        tools=[
            Tool(
                name="get_database_schema",
                description="Get the current database schema information",
                inputSchema={
                    "type": "object",
                    "properties": {},
                    "required": []
                }
            ),
            Tool(
                name="execute_sql_query",
                description="Execute a SQL query and return results",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "sql": {
                            "type": "string",
                            "description": "The SQL query to execute"
                        }
                    },
                    "required": ["sql"]
                }
            ),
            Tool(
                name="text_to_sql",
                description="Convert natural language query to SQL using AI",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "query": {
                            "type": "string",
                            "description": "Natural language query to convert to SQL"
                        }
                    },
                    "required": ["query"]
                }
            ),
            Tool(
                name="summarize_results",
                description="Summarize SQL query results in natural language",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "query": {
                            "type": "string",
                            "description": "Original natural language query"
                        },
                        "sql": {
                            "type": "string",
                            "description": "SQL query that was executed"
                        },
                        "results": {
                            "type": "array",
                            "description": "Query results to summarize"
                        }
                    },
                    "required": ["query", "sql", "results"]
                }
            )
        ]
    )

@server.call_tool()
async def handle_call_tool(name: str, arguments: Dict[str, Any]) -> CallToolResult:
    """Handle tool calls"""
    
    if name == "get_database_schema":
        try:
            schema = db_manager.get_schema()
            return CallToolResult(
                content=[
                    TextContent(
                        type="text",
                        text=f"Database Schema:\n\n{schema}"
                    )
                ]
            )
        except Exception as e:
            return CallToolResult(
                content=[
                    TextContent(
                        type="text",
                        text=f"Error getting schema: {e}"
                    )
                ]
            )
    
    elif name == "execute_sql_query":
        try:
            sql = arguments.get("sql", "")
            if not sql.strip().upper().startswith('SELECT'):
                return CallToolResult(
                    content=[
                        TextContent(
                            type="text",
                            text="Error: Only SELECT queries are allowed for safety"
                        )
                    ]
                )
            
            results = db_manager.execute_query(sql)
            return CallToolResult(
                content=[
                    TextContent(
                        type="text",
                        text=f"Query executed successfully. Results: {json.dumps(results, indent=2)}"
                    )
                ]
            )
        except Exception as e:
            return CallToolResult(
                content=[
                    TextContent(
                        type="text",
                        text=f"Error executing query: {e}"
                    )
                ]
            )
    
    elif name == "text_to_sql":
        try:
            query = arguments.get("query", "")
            # For now, we'll use a simple mapping approach
            # In a real implementation, you'd call Ollama here
            sql_mapping = {
                "show me all users": "SELECT * FROM users",
                "what products did pedro order": "SELECT o.product FROM orders o JOIN users u ON o.user_id = u.id WHERE u.name = 'Pedro'",
                "list users with their order count": "SELECT u.name, COUNT(o.id) as order_count FROM users u LEFT JOIN orders o ON u.id = o.user_id GROUP BY u.id, u.name",
                "who ordered celular": "SELECT u.name FROM users u JOIN orders o ON u.id = o.user_id WHERE o.product = 'Celular'",
                "show users older than 30": "SELECT * FROM users WHERE age > 30"
            }
            
            # Simple keyword matching (you can enhance this)
            query_lower = query.lower()
            sql = None
            
            for key, value in sql_mapping.items():
                if key in query_lower:
                    sql = value
                    break
            
            if not sql:
                sql = "SELECT * FROM users LIMIT 5"  # Default fallback
            
            return CallToolResult(
                content=[
                    TextContent(
                        type="text",
                        text=f"Generated SQL: {sql}"
                    )
                ]
            )
        except Exception as e:
            return CallToolResult(
                content=[
                    TextContent(
                        type="text",
                        text=f"Error generating SQL: {e}"
                    )
                ]
            )
    
    elif name == "summarize_results":
        try:
            query = arguments.get("query", "")
            sql = arguments.get("sql", "")
            results = arguments.get("results", [])
            
            summary = f"Query: {query}\nSQL: {sql}\nResults: {len(results)} rows returned\n\n"
            
            if results:
                if isinstance(results, list) and len(results) > 0:
                    summary += "Sample results:\n"
                    for i, row in enumerate(results[:3]):  # Show first 3 rows
                        summary += f"  Row {i+1}: {row}\n"
            
            return CallToolResult(
                content=[
                    TextContent(
                        type="text",
                        text=summary
                    )
                ]
            )
        except Exception as e:
            return CallToolResult(
                content=[
                    TextContent(
                        type="text",
                        text=f"Error summarizing results: {e}"
                    )
                ]
            )
    
    else:
        return CallToolResult(
            content=[
                TextContent(
                    type="text",
                    text=f"Unknown tool: {name}"
                )
            ]
        )

async def main():
    """Run the MCP server"""
    async with stdio_server() as (read_stream, write_stream):
        await server.run(
            read_stream,
            write_stream,
            InitializationOptions(
                server_name="text2sql-mcp-server",
                server_version="1.0.0",
                capabilities=server.get_capabilities(
                    notification_options=None,
                    experimental_capabilities=None,
                ),
            ),
        )

if __name__ == "__main__":
    asyncio.run(main())
