
from http import HTTPStatus
from http import HTTPStatus
from pydantic import BaseModel

from src.application import exceptions as exc


class ErrorResponse(BaseModel):
    code: str
    detail_en: str
    detail_ru: str


# This dictionary maps application exceptions to HTTP status codes and error details.
EXCEPTION_MAP: dict[type[exc.ApplicationException], tuple[HTTPStatus, ErrorResponse]] = {
    exc.AccountNotFound: (
        HTTPStatus.NOT_FOUND,
        ErrorResponse(
            code="ACCOUNT_NOT_FOUND",
            detail_en="Account not found.",
            detail_ru="Счет не найден."
        )
    ),
    exc.TransactionNotFound: (
        HTTPStatus.NOT_FOUND,
        ErrorResponse(
            code="TRANSACTION_NOT_FOUND",
            detail_en="Transaction not found.",
            detail_ru="Транзакция не найдена."
        )
    ),
    exc.InsufficientFunds: (
        HTTPStatus.BAD_REQUEST,
        ErrorResponse(
            code="INSUFFICIENT_FUNDS",
            detail_en="Insufficient funds for the transfer.",
            detail_ru="Недостаточно средств для совершения перевода."
        )
    ),
    exc.SameAccountTransfer: (
        HTTPStatus.BAD_REQUEST,
        ErrorResponse(
            code="SAME_ACCOUNT_TRANSFER",
            detail_en="Source and destination accounts cannot be the same.",
            detail_ru="Счет списания и счет зачисления не могут совпадать."
        )
    ),
    exc.CurrencyMismatch: (
        HTTPStatus.BAD_REQUEST,
        ErrorResponse(
            code="CURRENCY_MISMATCH",
            detail_en="Account currency does not match transfer currency.",
            detail_ru="Валюта счета не совпадает с валютой перевода."
        )
    ),
}
