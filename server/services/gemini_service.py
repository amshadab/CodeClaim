import asyncio
import logging
from typing import TypeVar
from google import genai
from google.genai import types,errors
from pydantic import BaseModel
from server.config import settings
from server.exceptions.app_exception import AppException
from server.prompts.analysis_prompts import (
    build_file_selection_prompt,
    build_project_analysis_prompt,
)
from server.prompts.learning_prompts import build_learning_modules_prompt
from server.schemas.analysis_schema import (
    FileSelectionResult,
    ProjectAnalysisAIResult,
)
from server.schemas.learning_schema import LearningModulesAIResult

logger = logging.getLogger(__name__)

MAX_CONCURRENT_GEMINI_REQUESTS = 5
MAX_RETRIES = 3
INITIAL_RETRY_DELAY = 2
GEMINI_TIMEOUT_SECONDS = 45

MODEL_NAME = "gemini-3.5-flash-lite"

gemini_semaphore = asyncio.Semaphore(MAX_CONCURRENT_GEMINI_REQUESTS)
client=genai.Client(api_key=settings.GEMINI_API_KEY)

async def generate_response(model:str,prompt:str,config=None)->str:
    async with gemini_semaphore:
        retry_delay=INITIAL_RETRY_DELAY

        for attempt in range(MAX_RETRIES):
            try:
                response = await asyncio.wait_for(
                                       client.aio.models.generate_content(
                        model=model, contents=prompt, config=config
                    ),
                    timeout=GEMINI_TIMEOUT_SECONDS, 
                )
                if not response.text:
                    raise ValueError("Gemini returned an empty response.")
                return response.text
            except asyncio.TimeoutError:
                if attempt==MAX_RETRIES-1:
                    raise AppException("AI request timed out. Please try again.", status_code=504)
                logger.warning("Gemini timed out. Retrying in %s seconds...", retry_delay)
            except (errors.ServerError, errors.APIError) as error:
                status_code = getattr(error, "code", None)
                
                if status_code not in (429,500,502,503,504):
                    logger.error("Gemini rejected request (code=%s): %s", status_code, error)
                    raise AppException("AI service rejected the request.",status_code=502)

                if attempt==MAX_RETRIES-1:
                    raise AppException("AI service is currently busy. Please try again.", status_code=502)
                logger.warning("Gemini temporary error %s. Retrying in %s seconds...", status_code, retry_delay)

            await asyncio.sleep(retry_delay)
            retry_delay *= 2

    raise AppException("AI request failed. Please try again.", status_code=502)

async def select_important_files(repo_name:str,file_paths:list[str])->list[str]:
    file_list_text="\n".join(file_paths[:250])
    prompt = build_file_selection_prompt(repo_name,file_list_text)

    config=types.GenerateContentConfig(
        temperature=0.0,
        response_mime_type="application/json",
        response_schema=FileSelectionResult,
    )
    response_text=await generate_response(MODEL_NAME,prompt,config)
    result = FileSelectionResult.model_validate_json(response_text)

    valid_paths=[p for p in result.files if p in file_paths]
    return valid_paths[:10] if valid_paths else file_paths[:8]
                


async def analyze_project_code(repo_name:str,files_content:dict[str,str],)->ProjectAnalysisAIResult:
    code_bundle="\n\n".join(f"--- FILE: {path} ---\n{content}"
        for path, content in files_content.items())

    prompt=build_project_analysis_prompt(repo_name,code_bundle)
    config = types.GenerateContentConfig(
        temperature=0.2,
        response_mime_type="application/json",
        response_schema=ProjectAnalysisAIResult,
    )
    response_text = await generate_response(MODEL_NAME, prompt, config=config)
    return ProjectAnalysisAIResult.model_validate_json(response_text)

async def generate_learning_modules(repo_name:str,summary:str,tech_stack:list[str],architecture:str,files_content: dict[str, str],)->LearningModulesAIResult:
    code_bundle = "\n\n".join(
        f"--- FILE: {path} ---\n{content}"
        for path, content in files_content.items()
    )
    prompt = build_learning_modules_prompt(
        repo_name=repo_name,
        summary=summary,
        tech_stack=tech_stack,
        architecture=architecture,
        code_bundle=code_bundle,
    )
    config = types.GenerateContentConfig(
        temperature=0.3,
        response_mime_type="application/json",
        response_schema=LearningModulesAIResult,
    )
    response_text = await generate_response(MODEL_NAME, prompt, config=config)
    return LearningModulesAIResult.model_validate_json(response_text)