#!/usr/bin/env python3
"""
Text2SQL CLI Application
A simple command-line interface for converting natural language to SQL queries
using Ollama and local database.
"""

import click
import sys
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.prompt import Prompt
from rich import print as rprint
from query_processor import QueryProcessor
from database_setup import setup_database

console = Console()

@click.group()
@click.option('--model', default='qwen3:1.7b', help='Ollama model to use')
@click.pass_context
def cli(ctx, model):
    """Text2SQL CLI - Convert natural language to SQL queries"""
    ctx.ensure_object(dict)
    ctx.obj['model'] = model
    ctx.obj['processor'] = QueryProcessor(model)

@cli.command()
@click.pass_context
def setup(ctx):
    """Initialize the database with sample data"""
    console.print("🔧 Setting up database...", style="blue")
    setup_database()
    console.print("✅ Database setup complete!", style="green")

@cli.command()
@click.pass_context
def test(ctx):
    """Test connections to Ollama and database"""
    processor = ctx.obj['processor']
    console.print("🧪 Testing connections...", style="blue")
    
    if processor.test_connection():
        console.print("✅ All connections working!", style="green")
    else:
        console.print("❌ Connection test failed!", style="red")
        sys.exit(1)

@cli.command()
@click.pass_context
def schema(ctx):
    """Show database schema"""
    processor = ctx.obj['processor']
    schema_info = processor.get_database_info()
    
    console.print(Panel(schema_info, title="Database Schema", border_style="blue"))

@cli.command()
@click.argument('query', required=False)
@click.pass_context
def ask(ctx, query):
    """Ask a natural language question about the database"""
    processor = ctx.obj['processor']
    
    if not query:
        console.print("\n💬 Enter your question (or 'quit' to exit):", style="blue")
        console.print("Example: 'Show me all users and their orders'", style="dim")
        
        while True:
            query = Prompt.ask("\n[bold cyan]Question[/bold cyan]")
            
            if query.lower() in ['quit', 'exit', 'q']:
                console.print("👋 Goodbye!", style="green")
                break
            
            if not query.strip():
                continue
            
            process_single_query(processor, query)

@cli.command()
@click.argument('query')
@click.pass_context
def query(ctx, query):
    """Execute a single query and exit"""
    processor = ctx.obj['processor']
    process_single_query(processor, query)

def process_single_query(processor, user_query):
    """Process a single query and display results"""
    console.print(f"\n🔍 Processing: {user_query}", style="blue")
    
    result = processor.process_query(user_query)
    
    if result['success']:
        # Display SQL query
        console.print(Panel(
            result['sql_query'],
            title="Generated SQL",
            border_style="green"
        ))
        
        # Display results
        if result['results']:
            table = Table(title="Query Results")
            
            # Add columns
            for key in result['results'][0].keys():
                table.add_column(key, style="cyan")
            
            # Add rows
            for row in result['results']:
                table.add_row(*[str(row[key]) for key in row.keys()])
            
            console.print(table)
        
        # Display summary
        console.print(Panel(
            result['summary'],
            title="Summary",
            border_style="yellow"
        ))
        
    else:
        console.print(f"❌ Error: {result['error']}", style="red")

@cli.command()
@click.pass_context
def interactive(ctx):
    """Start interactive mode"""
    processor = ctx.obj['processor']
    
    console.print(Panel.fit(
        "[bold blue]Text2SQL Interactive Mode[/bold blue]\n"
        "Ask questions about your database in natural language!\n"
        "Type 'help' for examples, 'schema' for database info, or 'quit' to exit.",
        border_style="blue"
    ))
    
    while True:
        try:
            query = Prompt.ask("\n[bold cyan]Question[/bold cyan]")
            
            if query.lower() in ['quit', 'exit', 'q']:
                console.print("👋 Goodbye!", style="green")
                break
            elif query.lower() == 'help':
                show_help()
            elif query.lower() == 'schema':
                schema_info = processor.get_database_info()
                console.print(Panel(schema_info, title="Database Schema", border_style="blue"))
            elif not query.strip():
                continue
            else:
                process_single_query(processor, query)
                
        except KeyboardInterrupt:
            console.print("\n👋 Goodbye!", style="green")
            break
        except Exception as e:
            console.print(f"❌ Unexpected error: {e}", style="red")

def show_help():
    """Show example queries"""
    examples = [
        "Show me all users",
        "What products did Pedro order?",
        "List users with their order count",
        "Who ordered Celular?",
        "Show users older than 30",
        "What are all the products in the database?"
    ]
    
    table = Table(title="Example Queries")
    table.add_column("Example", style="cyan")
    
    for example in examples:
        table.add_row(example)
    
    console.print(table)

if __name__ == '__main__':
    cli()
