from fastapi.encoders import jsonable_encoder
from sqlalchemy.exc import IntegrityError as DBIntegrityError
from sqlalchemy.exc import NoResultFound as DBNoResultFound
from starlette import status
from starlette.requests import Request
from starlette.responses import JSONResponse
from stock_prices.log.core import get_logger

logger = get_logger(__name__)


def db_no_result_found_handler(
    request: Request,
    exception: Exception,
) -> JSONResponse:
    assert isinstance(exception, DBNoResultFound)

    logger.info(f"Handled sqlalchemy.exc.NoResultFound on {request.url}")

    output = {
        "detail": "Requested object not found in Database",
    }
    logger.warning(output)

    return JSONResponse(
        status_code=status.HTTP_404_NOT_FOUND,
        content=jsonable_encoder(output),
    )


def db_integrity_error_handler(
    request: Request,
    exception: Exception,
) -> JSONResponse:
    assert isinstance(exception, DBIntegrityError)

    logger.info(f"Handled sqlalchemy.exc.IntegrityError on {request.url}")

    output = {
        "detail": "Object already exists in Database",
    }
    logger.warning(output)

    return JSONResponse(
        status_code=status.HTTP_409_CONFLICT,
        content=jsonable_encoder(output),
    )
