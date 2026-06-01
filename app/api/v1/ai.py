from fastapi import APIRouter, Depends, HTTPException, status

from app.api.deps import get_current_tenant
from app.domain.models.tenant import Tenant
from app.schemas.ai import GenerateRequest, GenerateResponse
from app.services.ai_service import AIService

router = APIRouter(prefix="/ai", tags=["ai"])


@router.post("/generate", response_model=GenerateResponse)
async def generate_site(
    body: GenerateRequest,
    _: Tenant = Depends(get_current_tenant),
):
    try:
        service = AIService()
    except RuntimeError as e:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(e),
        )

    try:
        html, css = await service.generate_site(body.prompt)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"OpenAI error: {e}",
        )

    return GenerateResponse(html=html, css=css)
