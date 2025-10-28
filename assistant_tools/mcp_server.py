"""
MCP (Model Context Protocol) Server Implementation
Provides tool registration and execution for AI assistants
"""

import json
import asyncio
from typing import Dict, Any, List, Optional, Callable
from dataclasses import dataclass, asdict
from enum import Enum
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

class ToolStatus(Enum):
    """Tool execution status"""
    SUCCESS = "success"
    ERROR = "error"
    PENDING = "pending"
    TIMEOUT = "timeout"

@dataclass
class ToolParameter:
    """Tool parameter definition"""
    name: str
    type: str
    description: str
    required: bool = True
    default: Any = None

@dataclass
class Tool:
    """Tool definition for MCP"""
    name: str
    description: str
    parameters: List[ToolParameter]
    handler: Optional[Callable] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert tool to dictionary for protocol"""
        return {
            "name": self.name,
            "description": self.description,
            "parameters": [
                {
                    "name": p.name,
                    "type": p.type,
                    "description": p.description,
                    "required": p.required,
                    "default": p.default
                } for p in self.parameters
            ]
        }

class MCPServer:
    """Model Context Protocol Server"""
    
    def __init__(self):
        self.tools: Dict[str, Tool] = {}
        self.execution_history: List[Dict[str, Any]] = []
        self._running = False
        
    def register_tool(self, tool: Tool) -> None:
        """Register a tool with the MCP server"""
        if tool.name in self.tools:
            logger.warning(f"Tool '{tool.name}' already registered, overwriting")
        self.tools[tool.name] = tool
        logger.info(f"Registered tool: {tool.name}")
        
    def unregister_tool(self, tool_name: str) -> bool:
        """Unregister a tool from the MCP server"""
        if tool_name in self.tools:
            del self.tools[tool_name]
            logger.info(f"Unregistered tool: {tool_name}")
            return True
        return False
        
    def list_tools(self) -> List[Dict[str, Any]]:
        """List all available tools"""
        return [tool.to_dict() for tool in self.tools.values()]
        
    async def execute_tool(
        self,
        tool_name: str,
        parameters: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Execute a registered tool"""
        
        execution_id = f"{tool_name}_{datetime.now().isoformat()}"
        result = {
            "tool": tool_name,
            "execution_id": execution_id,
            "parameters": parameters,
            "status": ToolStatus.PENDING.value,
            "result": None,
            "error": None,
            "timestamp": datetime.now().isoformat()
        }
        
        try:
            if tool_name not in self.tools:
                raise ValueError(f"Tool '{tool_name}' not found")
                
            tool = self.tools[tool_name]
            
            # Validate parameters
            self._validate_parameters(tool, parameters)
            
            # Execute tool handler
            if tool.handler:
                if asyncio.iscoroutinefunction(tool.handler):
                    result["result"] = await tool.handler(**parameters)
                else:
                    result["result"] = tool.handler(**parameters)
                result["status"] = ToolStatus.SUCCESS.value
            else:
                raise ValueError(f"Tool '{tool_name}' has no handler")
                
        except Exception as e:
            logger.error(f"Error executing tool '{tool_name}': {str(e)}")
            result["status"] = ToolStatus.ERROR.value
            result["error"] = str(e)
            
        finally:
            # Store execution history
            self.execution_history.append(result)
            if len(self.execution_history) > 100:  # Keep last 100 executions
                self.execution_history.pop(0)
                
        return result
        
    def _validate_parameters(
        self,
        tool: Tool,
        parameters: Dict[str, Any]
    ) -> None:
        """Validate tool parameters"""
        
        # Check required parameters
        for param in tool.parameters:
            if param.required and param.name not in parameters:
                if param.default is not None:
                    parameters[param.name] = param.default
                else:
                    raise ValueError(f"Required parameter '{param.name}' not provided")
                    
        # Check for unknown parameters
        valid_params = {p.name for p in tool.parameters}
        unknown_params = set(parameters.keys()) - valid_params
        if unknown_params:
            logger.warning(f"Unknown parameters provided: {unknown_params}")
            
    def get_execution_history(
        self,
        limit: int = 10,
        tool_name: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Get execution history"""
        history = self.execution_history
        
        if tool_name:
            history = [h for h in history if h["tool"] == tool_name]
            
        return history[-limit:]
        
    async def handle_request(self, request: Dict[str, Any]) -> Dict[str, Any]:
        """Handle MCP protocol request"""
        
        request_type = request.get("type")
        
        if request_type == "list_tools":
            return {
                "type": "tools_list",
                "tools": self.list_tools()
            }
            
        elif request_type == "execute_tool":
            tool_name = request.get("tool")
            parameters = request.get("parameters", {})
            result = await self.execute_tool(tool_name, parameters)
            return {
                "type": "tool_result",
                "result": result
            }
            
        elif request_type == "get_history":
            limit = request.get("limit", 10)
            tool_name = request.get("tool_name")
            history = self.get_execution_history(limit, tool_name)
            return {
                "type": "execution_history",
                "history": history
            }
            
        else:
            return {
                "type": "error",
                "error": f"Unknown request type: {request_type}"
            }
            
    async def start_server(self, host: str = "0.0.0.0", port: int = 8080):
        """Start the MCP server"""
        self._running = True
        
        async def handle_client(reader, writer):
            """Handle client connection"""
            addr = writer.get_extra_info('peername')
            logger.info(f"Client connected from {addr}")
            
            try:
                while self._running:
                    # Read request (assuming JSON protocol)
                    data = await reader.read(4096)
                    if not data:
                        break
                        
                    try:
                        request = json.loads(data.decode())
                        response = await self.handle_request(request)
                        
                        # Send response
                        response_data = json.dumps(response).encode()
                        writer.write(response_data)
                        await writer.drain()
                        
                    except json.JSONDecodeError as e:
                        logger.error(f"Invalid JSON received: {e}")
                        error_response = json.dumps({
                            "type": "error",
                            "error": "Invalid JSON"
                        }).encode()
                        writer.write(error_response)
                        await writer.drain()
                        
            except Exception as e:
                logger.error(f"Error handling client: {e}")
            finally:
                writer.close()
                await writer.wait_closed()
                logger.info(f"Client disconnected from {addr}")
                
        server = await asyncio.start_server(
            handle_client, host, port
        )
        
        addr = server.sockets[0].getsockname()
        logger.info(f"MCP Server running on {addr[0]}:{addr[1]}")
        
        async with server:
            await server.serve_forever()
            
    def stop_server(self):
        """Stop the MCP server"""
        self._running = False
        logger.info("MCP Server stopping...")

# Example usage
if __name__ == "__main__":
    import sys
    
    # Setup logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Create server
    server = MCPServer()
    
    # Register example tool
    def example_tool_handler(message: str) -> str:
        return f"Processed: {message}"
        
    example_tool = Tool(
        name="example_echo",
        description="Example tool that echoes a message",
        parameters=[
            ToolParameter(
                name="message",
                type="string",
                description="Message to echo"
            )
        ],
        handler=example_tool_handler
    )
    
    server.register_tool(example_tool)
    
    # Start server
    try:
        asyncio.run(server.start_server())
    except KeyboardInterrupt:
        server.stop_server()
        sys.exit(0)