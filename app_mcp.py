#!/usr/bin/env python3
"""
Text2SQL CLI Application with MCP
A command-line interface for converting natural language to SQL queries
using MCP (Model Context Protocol) and Ollama.
"""

import asyncio
import click
import sys
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.prompt import Prompt
from rich import print as rprint
from mcp_client import MCPText2SQLClient
from database_setup import setup_database

console = Console()

@click.group()
@click.option('--model', default='qwen3:1.7b', help='Ollama model to use')
@click.pass_context
def cli(ctx, model):
    """Text2SQL CLI with MCP - Convert natural language to SQL queries"""
    ctx.ensure_object(dict)
    ctx.obj['model'] = model
    ctx.obj['client'] = None

@cli.command()
@click.pass_context
def setup(ctx):
    """Initialize the database with sample data"""
    console.print("🔧 Setting up database...", style="blue")
    setup_database()
    console.print("✅ Database setup complete!", style="green")

@cli.command()
@click.pass_context
async def test(ctx):
    """Test connections to MCP server and Ollama"""
    console.print("🧪 Testing MCP connections...", style="blue")
    
    client = MCPText2SQLClient(ctx.obj['model'])
    
    try:
        await client.connect()
        
        # Test MCP server connection
        schema = await client.get_schema()
        console.print("✅ MCP server connection successful", style="green")
        
        # Test Ollama connection
        test_response = client.call_ollama("Hello", "You are a test assistant.")
        console.print("✅ Ollama connection successful", style="green")
        
        console.print("✅ All connections working!", style="green")
        
    except Exception as e:
        console.print(f"❌ Connection test failed: {e}", style="red")
        sys.exit(1)
    finally:
        await client.disconnect()

@cli.command()
@click.pass_context
async def schema(ctx):
    """Show database schema via MCP"""
    client = MCPText2SQLClient(ctx.obj['model'])
    
    try:
        await client.connect()
        schema_info = await client.get_schema()
        console.print(Panel(schema_info, title="Database Schema (via MCP)", border_style="blue"))
    except Exception as e:
        console.print(f"❌ Error: {e}", style="red")
    finally:
        await client.disconnect()

@cli.command()
@click.argument('query', required=False)
@click.pass_context
async def ask(ctx, query):
    """Ask a natural language question about the database using MCP"""
    client = MCPText2SQLClient(ctx.obj['model'])
    
    try:
        await client.connect()
        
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
                
                await process_single_query(client, query)
        else:
            await process_single_query(client, query)
            
    except Exception as e:
        console.print(f"❌ Error: {e}", style="red")
    finally:
        await client.disconnect()

@cli.command()
@click.argument('query')
@click.pass_context
async def query(ctx, query):
    """Execute a single query using MCP and exit"""
    client = MCPText2SQLClient(ctx.obj['model'])
    
    try:
        await client.connect()
        await process_single_query(client, query)
    except Exception as e:
        console.print(f"❌ Error: {e}", style="red")
    finally:
        await client.disconnect()

async def process_single_query(client, user_query):
    """Process a single query and display results"""
    console.print(f"\n🔍 Processing: {user_query}", style="blue")
    
    result = await client.process_query(user_query)
    
    if result['success']:
        # Display SQL query
        console.print(Panel(
            result['sql_query'],
            title="Generated SQL (via MCP)",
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
            title="Summary (via MCP)",
            border_style="yellow"
        ))
        
    else:
        console.print(f"❌ Error: {result['error']}", style="red")

@cli.command()
@click.pass_context
async def interactive(ctx):
    """Start interactive mode with MCP"""
    client = MCPText2SQLClient(ctx.obj['model'])
    
    try:
        await client.connect()
        
        console.print(Panel.fit(
            "[bold blue]Text2SQL Interactive Mode (MCP)[/bold blue]\n"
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
                    schema_info = await client.get_schema()
                    console.print(Panel(schema_info, title="Database Schema (via MCP)", border_style="blue"))
                elif not query.strip():
                    continue
                else:
                    await process_single_query(client, query)
                    
            except KeyboardInterrupt:
                console.print("\n👋 Goodbye!", style="green")
                break
            except Exception as e:
                console.print(f"❌ Unexpected error: {e}", style="red")
                
    except Exception as e:
        console.print(f"❌ Failed to connect: {e}", style="red")
    finally:
        await client.disconnect()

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

# Helper function to run async commands
def run_async_command(command_func, *args, **kwargs):
    """Helper to run async click commands"""
    return asyncio.run(command_func(*args, **kwargs))

# Patch click commands to handle async
def make_async_command(cmd):
    original_callback = cmd.callback
    cmd.callback = lambda *args, **kwargs: run_async_command(original_callback, *args, **kwargs)

make_async_command(test)
make_async_command(schema)
make_async_command(ask)
make_async_command(query)
make_async_command(interactive)

if __name__ == '__main__':
    cli()
