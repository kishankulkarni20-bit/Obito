import base64
import logging

from fastapi import APIRouter, File, HTTPException, UploadFile
from openai import OpenAIError
from pydantic import BaseModel
from starlette.concurrency import run_in_threadpool

from app.voice.service import VoiceConfigurationError, process_voice_turn

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/voice", tags=["voice"])
MAX_AUDIO_SIZE = 25 * 1024 * 1024


class VoiceTurnResponse(BaseModel):
    transcript: str
    reply: str
    audio_base64: str
    audio_content_type: str = "audio/mpeg"


@router.post("/turn", response_model=VoiceTurnResponse)
async def voice_turn(audio: UploadFile = File(...)) -> VoiceTurnResponse:
    audio_data = await audio.read(MAX_AUDIO_SIZE + 1)
    if not audio_data:
        raise HTTPException(status_code=400, detail="The uploaded audio is empty.")
    if len(audio_data) > MAX_AUDIO_SIZE:
        raise HTTPException(status_code=413, detail="Audio must be 25 MB or smaller.")

    try:
        transcript, reply, spoken_audio = await run_in_threadpool(
            process_voice_turn,
            audio_data,
            audio.filename or "recording.webm",
            audio.content_type or "audio/webm",
        )
    except VoiceConfigurationError as error:
        raise HTTPException(status_code=503, detail=str(error)) from error
    except OpenAIError as error:
        logger.exception("Voice provider request failed")
        raise HTTPException(
            status_code=502,
            detail="The voice provider could not complete the request.",
        ) from error

    if not transcript.strip() or not reply.strip() or not spoken_audio:
        raise HTTPException(
            status_code=502,
            detail="The voice provider returned an incomplete response.",
        )

    return VoiceTurnResponse(
        transcript=transcript,
        reply=reply,
        audio_base64=base64.b64encode(spoken_audio).decode("ascii"),
    )
