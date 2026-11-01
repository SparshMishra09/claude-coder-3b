"""
Colab Direct Notebook Automation via Colab-MCP
Connects to your active Colab notebook and controls code execution via MCP.
"""

import sys
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

import asyncio
import logging
import webbrowser
from contextlib import AsyncExitStack

from colab_mcp.websocket_server import ColabWebSocketServer, COLAB
from colab_mcp.session import ColabProxyClient

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")

NOTEBOOK_URL_BASE = "https://colab.research.google.com/drive/1VGxANNuDmgKAGf4XXdt6dvqGoXJOigAM"

async def main():
    server = ColabWebSocketServer()
    async with server:
        colab_url = f"{NOTEBOOK_URL_BASE}#mcpProxyToken={server.token}&mcpProxyPort={server.port}"
        print("\n" + "="*60, flush=True)
        print(" [Colab MCP] Connecting to your active Google Colab notebook...", flush=True)
        print("="*60, flush=True)
        print(f"[+] WebSocket Port: {server.port}", flush=True)
        print(f"[+] Security Token: {server.token}", flush=True)
        print(f"\nOpening your notebook in your browser:\n{colab_url}\n", flush=True)
        
        webbrowser.open(colab_url)
        
        print("Waiting for Colab to connect to the MCP server...", flush=True)
        print("-> A dialog 'Connect to a local Colab MCP server' will appear in your notebook.")
        print("-> Simply click 'Connect'!", flush=True)
        
        proxy_client = ColabProxyClient(server)
        async with proxy_client:
            try:
                await asyncio.wait_for(server.connection_live.wait(), timeout=180.0)
                print("\n[SUCCESS] Google Colab is CONNECTED to the local MCP server!", flush=True)
                
                # Await proxy client initialization
                await proxy_client.await_proxy_connection()
                client = proxy_client.client_factory()
                
                print("\nListing available tools from Google Colab:", flush=True)
                tools = await client.list_tools()
                print(f"Available tools: {[t.name for t in tools]}", flush=True)
                
                # Keep session alive
                while server.connection_live.is_set():
                    await asyncio.sleep(2)
                    
            except asyncio.TimeoutError:
                print("\n[TIMEOUT] Connection timed out after 180 seconds.", flush=True)

if __name__ == "__main__":
    asyncio.run(main())
