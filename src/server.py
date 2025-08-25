from fastmcp import FastMCP
from googleapiclient.discovery import build
from auth import authenticate_and_save_credentials, load_credentials
from file_utils import read_file_content
import sys


mcp = FastMCP(name="gdrive", version="0.1.0")
creds = load_credentials()
drive_service = build("drive", "v3", credentials=creds)


@mcp.tool(name="gdrive_search", description="Search files in Google Drive")
async def gdrive_search(query: str):
    """Search Google Drive files containing `query` in their content or metadata."""
    res = drive_service.files().list(
        q=f"fullText contains '{query}'",
        pageSize=20,  # increase as needed
        fields="files(id,name,mimeType,modifiedTime,size)",
    ).execute()

    files = res.get("files", [])
    text = "\n".join(
        f"{f['name']} ({f['mimeType']}) - ID: {f['id']} - URI: gdrive://files/{f['id']}"
        for f in files
    )
    # TO DO: @vchordia try OCR on images and use the text for the search for better results
    return {"content": [{"type": "text", "text": f"Found {len(files)} files:\n{text}"}]}

@mcp.resource(uri="gdrive://files/{file_id}")
async def read_file(file_id: str):
    """Return the contents of a specific Google Drive file by ID."""
    result = read_file_content(drive_service, file_id)
    return {
        "contents": [
            {
                "uri": f"gdrive://files/{file_id}",
                "mimeType": result["mimeType"],
                "text": result["content"],
            }
        ]
    }

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "auth":
        authenticate_and_save_credentials()
    else:
        mcp.run()


# import sys
# import asyncio
# from googleapiclient.discovery import build
# from auth import authenticate_and_save_credentials, load_credentials
# from file_utils import read_file_content

# from mcp.server import Server
# from mcp.server.stdio import stdio_server
# from mcp.types import (
#     ListToolsResult,
#     Tool,
#     CallToolResult,
# )


# def create_server(drive_service):
#     server = Server(name="gdrive", version="0.1.0")

#     # --- List available tools ---
#     @server.list_tools()
#     async def list_tools(_request) -> ListToolsResult:
#         return ListToolsResult(
#             tools=[
#                 Tool(
#                     name="gdrive_search",
#                     description="Search files in Google Drive",
#                     inputSchema={
#                         "type": "object",
#                         "properties": {
#                             "query": {"type": "string", "description": "Search query"}
#                         },
#                         "required": ["query"],
#                     },
#                 ),
#                 Tool(
#                     name="gdrive_read_file",
#                     description="Read file contents from Google Drive by ID",
#                     inputSchema={
#                         "type": "object",
#                         "properties": {
#                             "file_id": {"type": "string", "description": "File ID"}
#                         },
#                         "required": ["file_id"],
#                     },
#                 ),
#             ]
#         )

#     # --- Handle tool execution ---
#     @server.call_tool()
#     async def call_tool(request) -> CallToolResult:
#         name = request.params.name
#         args = request.params.arguments or {}

#         if name == "gdrive_search":
#             query = args.get("query")
#             res = drive_service.files().list(
#                 q=f"fullText contains '{query}'",
#                 pageSize=10,
#                 fields="files(id,name,mimeType,modifiedTime,size)",
#             ).execute()
#             files = res.get("files", [])
#             text = "\n".join(
#                 f"{f['name']} ({f['mimeType']}) - ID: {f['id']}" for f in files
#             )
#             return CallToolResult(content=[{"type": "text", "text": f"Found {len(files)} files:\n{text}"}])

#         elif name == "gdrive_read_file":
#             file_id = args.get("file_id")
#             result = read_file_content(drive_service, file_id)
#             return CallToolResult(content=[
#                 {"type": "text", "text": result["content"], "mimeType": result["mimeType"]}
#             ])

#         else:
#             raise ValueError(f"Unknown tool: {name}")

#     return server


# async def main():
#     creds = load_credentials()
#     drive_service = build("drive", "v3", credentials=creds)
#     server = create_server(drive_service)

#     async with stdio_server() as (read_stream, write_stream):
#         await server.run(read_stream, write_stream)


# if __name__ == "__main__":
#     if len(sys.argv) > 1 and sys.argv[1] == "auth":
#         authenticate_and_save_credentials()
#     else:
#         asyncio.run(main())