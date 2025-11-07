import sqlite3
from typing import List, Dict, Any, Optional
import json

class SQLEngine:
    def __init__(self, db_path: str = "database.db"):
        self.db_path = db_path
    
    def execute_query(self, sql: str) -> List[Dict[str, Any]]:
        """Execute SQL query and return results as list of dictionaries"""
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row  # This allows accessing columns by name
            cursor = conn.cursor()
            
            cursor.execute(sql)
            
            if sql.strip().upper().startswith('SELECT'):
                # For SELECT queries, fetch results
                rows = cursor.fetchall()
                results = []
                for row in rows:
                    results.append(dict(row))
                return results
            else:
                # For INSERT, UPDATE, DELETE queries
                conn.commit()
                return [{"affected_rows": cursor.rowcount}]
                
        except sqlite3.Error as e:
            raise Exception(f"Database error: {e}")
        except Exception as e:
            raise Exception(f"Query execution error: {e}")
        finally:
            if conn:
                conn.close()
    
    def get_schema(self) -> str:
        """Get database schema information"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Get table information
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
    
    def validate_sql(self, sql: str) -> bool:
        """Basic SQL validation"""
        sql_upper = sql.strip().upper()
        
        # Check for dangerous operations
        dangerous_keywords = ['DROP', 'DELETE', 'UPDATE', 'INSERT', 'ALTER', 'CREATE']
        has_dangerous = any(keyword in sql_upper for keyword in dangerous_keywords)
        
        # For now, only allow SELECT queries for safety
        if not sql_upper.startswith('SELECT'):
            raise Exception("Only SELECT queries are allowed for safety")
        
        return True
    
    def format_results(self, results: List[Dict[str, Any]]) -> str:
        """Format results for display"""
        if not results:
            return "No results found."
        
        if len(results) == 1 and "affected_rows" in results[0]:
            return f"Query executed successfully. {results[0]['affected_rows']} rows affected."
        
        # Format as table
        headers = list(results[0].keys())
        formatted = " | ".join(headers) + "\n"
        formatted += "-" * len(formatted) + "\n"
        
        for row in results:
            formatted += " | ".join(str(row[header]) for header in headers) + "\n"
        
        return formatted
