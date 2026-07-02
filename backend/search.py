from fastapi import APIRouter, HTTPException
from backend.services.search_service import search_plant

router = APIRouter()


@router.get("/plants/search")
def get_plant(name: str):

    plant = search_plant(name)

    if plant is None:
        raise HTTPException(
            status_code=404,
            detail="Plant not found"
        )

    return plant