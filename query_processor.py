from typing import Dict, Any, Tuple
from ollama_client import OllamaClient
from sql_engine import SQLEngine

class QueryProcessor:
    def __init__(self, model: str = "qwen3:1.7b"):
        self.ollama_client = OllamaClient(model)
        self.sql_engine = SQLEngine()
    
    def process_query(self, user_query: str) -> Dict[str, Any]:
        """Process a natural language query and return results"""
        try:
            # Step 1: Convert natural language to SQL
            print("🤖 Converting query to SQL...")
            sql_query = self.ollama_client.text_to_sql(user_query)
            print(f"📝 Generated SQL: {sql_query}")
            
            # Step 2: Validate SQL
            print("🔍 Validating SQL...")
            self.sql_engine.validate_sql(sql_query)
            
            # Step 3: Execute SQL
            print("⚡ Executing query...")
            results = self.sql_engine.execute_query(sql_query)
            
            # Step 4: Summarize results
            print("📊 Summarizing results...")
            summary = self.ollama_client.summarize_results(user_query, results, sql_query)
            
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
    
    def get_database_info(self) -> str:
        """Get database schema information"""
        return self.sql_engine.get_schema()
    
    def test_connection(self) -> bool:
        """Test connection to Ollama and database"""
        try:
            # Test Ollama connection
            test_response = self.ollama_client.generate("Hello", "You are a test assistant.")
            print("✅ Ollama connection successful")
            
            # Test database connection
            schema = self.sql_engine.get_schema()
            print("✅ Database connection successful")
            
            return True
        except Exception as e:
            print(f"❌ Connection test failed: {e}")
            return False
