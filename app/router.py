
from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from typing import List, Optional
from app.utils.io_utils import read_text_file, list_to_json_response, dict_to_json_response
from app.handlers.router import pick_handler
from app.utils.timeouts import with_timeout
import asyncio

__all__ = ["api_router"]

api_router = APIRouter(prefix="/api")

@api_router.post("/")
async def analyze(
    questions: UploadFile = File(..., alias="questions.txt"),
    files: Optional[List[UploadFile]] = File(default=None)
):
    try:
        qtext = await read_text_file(questions)

        # Decide response shape
        wants_array = "respond with a json array" in qtext.lower() or "json array of" in qtext.lower()
        wants_object = "respond with a json object" in qtext.lower() or "json object containing" in qtext.lower()

        # Choose handler
        handler = pick_handler(qtext)

        # Enforce a strict wall-clock budget (<= 170s to be safe)
        # (Your platform’s total request timeout is 300s; we leave buffer)
        result = await with_timeout(
            handler.run(qtext, files or []),
            seconds=170
        )

        # Fallback if handler returned nothing
        if result is None:
            result = [] if wants_array else {}

        # Ensure the shape matches asked format
        if wants_array:
            if not isinstance(result, list):
                # Try to coerce to list
                result = list(result.values()) if isinstance(result, dict) else [str(result)]
            return list_to_json_response(result)

        if wants_object:
            if not isinstance(result, dict):
                # Coerce to minimal object
                result = {"answer": result}
            return dict_to_json_response(result)

        # If unspecified, return what the handler produced
        return list_to_json_response(result) if isinstance(result, list) else dict_to_json_response(result)

    except asyncio.TimeoutError:
        # Always return correct structure on timeout
        if "json array" in (qtext or "").lower():
            return list_to_json_response(["TIMEOUT"])
        return dict_to_json_response({"error": "TIMEOUT"})
    except Exception as e:
        # Never crash — return valid JSON structure
        if "json array" in (qtext or "").lower():
            return list_to_json_response([f"ERROR: {type(e).__name__}"])
        return dict_to_json_response({"error": str(e)})
