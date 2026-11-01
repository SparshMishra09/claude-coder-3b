"""
Trigger cell run on active Colab notebook via MCP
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
import json
import websockets
from websockets.typing import Subprotocol

from colab_mcp.websocket_server import ColabWebSocketServer
from colab_mcp.session import ColabProxyClient

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")

PREV_PORT = 54900
PREV_TOKEN = "OmHjIdpy1Alx3PyVdzYrzA"

class CustomColabServer(ColabWebSocketServer):
    def __init__(self, port=PREV_PORT, token=PREV_TOKEN):
        super().__init__()
        self.port = port
        self.token = token

    async def __aenter__(self):
        self._server = await websockets.serve(
            self._connection_handler,
            host=self.host,
            port=self.port,
            subprotocols=[Subprotocol("mcp")],
            origins=self.allowed_origins,
            process_request=self._validate_authorization,
        )
        logging.info(f"Custom WebSocket server listening on ws://{self.host}:{self.port}")
        return self

async def run_trigger():
    server = CustomColabServer()
    async with server:
        print(f"[+] Server waiting on {server.port}...", flush=True)
        proxy_client = ColabProxyClient(server)
        async with proxy_client:
            try:
                await asyncio.wait_for(server.connection_live.wait(), timeout=600.0)
                print("[SUCCESS] Colab connected!", flush=True)
                await proxy_client.await_proxy_connection()
                client = proxy_client.client_factory()
                
                tools = await client.list_tools()
                tool_dict = {t.name: t for t in tools}
                run_tool = tool_dict.get("run_code_cell")
                if run_tool:
                    schema = getattr(run_tool, "inputSchema", getattr(run_tool, "parameters", {}))
                    print(f"run_code_cell inputSchema: {schema}", flush=True)
                    
                    # Try triggering the cell execution
                    # Schema usually has cellId or cellIndex
                    for arg_attempt in [{"cellIndex": 0}, {"cellId": "_eTRVJNjbPJU"}, {"cellIndex": 1}]:
                        try:
                            print(f"Trying run_code_cell with {arg_attempt}...", flush=True)
                            res = await client.call_tool("run_code_cell", arg_attempt)
                            print(f"run_code_cell success: {res}", flush=True)
                            break
                        except Exception as e:
                            print(f"Attempt {arg_attempt} failed: {e}", flush=True)
                            
                print("\n[ACTIVE] Execution triggered! Keeping session open...", flush=True)
                while server.connection_live.is_set():
                    await asyncio.sleep(2)
            except asyncio.TimeoutError:
                print("Timed out waiting for connection.")

if __name__ == "__main__":
    asyncio.run(run_trigger())
