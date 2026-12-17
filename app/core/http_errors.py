from pydantic import BaseModel


class ErrorResponse(BaseModel):
    detail: str


def error_responses(descriptions: dict[int, str]) -> dict:
    return {
        code: {"model": ErrorResponse, "description": description}
        for code, description in descriptions.items()
    }
