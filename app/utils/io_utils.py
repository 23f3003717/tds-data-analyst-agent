from fastapi.responses import JSONResponse
from fastapi import UploadFile

async def read_text_file(f: UploadFile) -> str:
    content = await f.read()
    return content.decode("utf-8", errors="ignore")

def list_to_json_response(items):
    return JSONResponse(content=items)

def dict_to_json_response(obj):
    return JSONResponse(content=obj)
