# Text2SQL CLI Application

A simple and clean command-line interface for converting natural language queries to SQL using Ollama and local database operations.

## Features

- 🤖 **Natural Language to SQL**: Convert plain English questions to SQL queries
- 🗄️ **Local Database**: Works with SQLite database
- 🧠 **Local AI**: Uses Ollama with Qwen 1.7B model locally
- 📊 **Rich Output**: Beautiful formatted results with tables and summaries
- 🔒 **Safe Queries**: Only allows SELECT operations for safety
- 🎯 **Interactive Mode**: Chat-like interface for multiple queries

## Architecture

```
┌─────────────┐    ┌──────────────┐    ┌─────────────┐    ┌─────────────┐
│   CLI App   │───▶│ Query Proc.  │───▶│ Ollama      │───▶│ SQL Engine  │
│  (app.py)   │    │              │    │ Client      │    │             │
└─────────────┘    └──────────────┘    └─────────────┘    └─────────────┘
                                                              │
                                                              ▼
                                                       ┌─────────────┐
                                                       │ SQLite DB   │
                                                       │             │
                                                       └─────────────┘
```

## Prerequisites

1. **Ollama**: Install and run Ollama locally
   ```bash
   # Install Ollama (macOS)
   curl -fsSL https://ollama.ai/install.sh | sh
   
   # Start Ollama service
   ollama serve
   
   # Pull Qwen 1.7B model
   ollama pull qwen:1.7b
   ```

2. **Python**: Python 3.8+ with pip

## Installation

1. **Clone or create the project directory**
2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Setup the database**:
   ```bash
   python app.py setup
   ```

4. **Test connections**:
   ```bash
   python app.py test
   ```

## Usage

### Interactive Mode (Recommended)
```bash
python app.py interactive
```

### Single Query
```bash
python app.py query "Show me all users"
```

### Ask Mode (Interactive with single query)
```bash
python app.py ask "What products did Pedro order?"
```

### View Database Schema
```bash
python app.py schema
```

## Example Queries

Try these natural language queries:

- "Show me all users"
- "What products did Pedro order?"
- "List users with their order count"
- "Who ordered Celular?"
- "Show users older than 30"
- "What are all the products in the database?"

## Database Schema

The application comes with a sample database containing:

**Users Table:**
- `id` (INTEGER PRIMARY KEY)
- `name` (TEXT)
- `age` (INTEGER)

**Orders Table:**
- `id` (INTEGER PRIMARY KEY)
- `user_id` (INTEGER, FOREIGN KEY)
- `product` (TEXT)

**Sample Data:**
- Pedro (28) - ordered Livro, Notebook
- Ana (32) - ordered Celular
- Carlos (40) - ordered Cadeira

## Commands

| Command | Description |
|---------|-------------|
| `setup` | Initialize database with sample data |
| `test` | Test connections to Ollama and database |
| `schema` | Show database schema |
| `ask [query]` | Ask a single question |
| `query [query]` | Execute a single query |
| `interactive` | Start interactive mode |

## Configuration

### Using Different Models
```bash
python app.py --model llama2:7b interactive
```

### Database Path
Modify `sql_engine.py` to change the database path:
```python
self.db_path = "your_database.db"
```

## Safety Features

- **Read-only by default**: Only SELECT queries are allowed
- **SQL validation**: Basic validation to prevent dangerous operations
- **Error handling**: Graceful error handling and user-friendly messages

## Troubleshooting

### Ollama Connection Issues
1. Ensure Ollama is running: `ollama serve`
2. Check if model is available: `ollama list`
3. Pull the model if needed: `ollama pull qwen:1.7b`

### Database Issues
1. Run setup: `python app.py setup`
2. Check database file exists: `ls database.db`
3. Verify schema: `python app.py schema`

### Python Dependencies
```bash
pip install --upgrade -r requirements.txt
```

## Development

### Project Structure
```
text2sql/
├── app.py              # Main CLI application
├── ollama_client.py    # Ollama API client
├── sql_engine.py       # Database operations
├── query_processor.py  # Query orchestration
├── database_setup.py   # Database initialization
├── requirements.txt    # Python dependencies
├── database.db         # SQLite database
└── README.md          # This file
```

### Adding New Features
1. **New Models**: Modify `ollama_client.py`
2. **New Database**: Update `sql_engine.py`
3. **New Commands**: Add to `app.py`

## License

This project is open source and available under the MIT License.
