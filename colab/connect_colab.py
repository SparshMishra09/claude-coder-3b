"""
Direct Google Colab MCP Launcher
Starts the official Google Colab MCP server, opens Google Colab in your default browser,
and connects your session.
"""

import sys
import os
import asyncio
import logging
import webbrowser

from colab_mcp.websocket_server import ColabWebSocketServer, COLAB, SCRATCH_PATH

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")

async def main():
    server = ColabWebSocketServer()
    async with server:
        colab_url = f"{COLAB}{SCRATCH_PATH}#mcpProxyToken={server.token}&mcpProxyPort={server.port}"
        logging.info(f"Local MCP WebSocket Server listening on port: {server.port}")
        logging.info(f"Security Token: {server.token}")
        logging.info(f"CONNECT_URL: {colab_url}")
        
        # Save URL for automated tools
        with open("colab/colab_session_url.txt", "w", encoding="utf-8") as f:
            f.write(colab_url)
            
        print(f"\n[+] Colab MCP URL: {colab_url}", flush=True)
        try:
            webbrowser.open(colab_url)
        except Exception as e:
            logging.error(f"Could not open browser automatically: {e}")
            
        logging.info("Waiting for Colab in your browser to connect...")
        
        try:
            await asyncio.wait_for(server.connection_live.wait(), timeout=300.0)
            logging.info("SUCCESS: Google Colab is now CONNECTED to your local MCP bridge!")
            
            # Keep alive while user runs session
            while server.connection_live.is_set():
                await asyncio.sleep(2)
                
        except asyncio.TimeoutError:
            logging.warning("Timed out waiting for browser connection (300s).")

if __name__ == "__main__":
    asyncio.run(main())
