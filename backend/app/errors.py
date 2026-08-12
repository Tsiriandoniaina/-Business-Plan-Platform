"""Uniform error handling for the API."""
from flask import Flask, jsonify
from marshmallow import ValidationError
from werkzeug.exceptions import HTTPException


class APIError(Exception):
    def __init__(self, message: str, status: int = 400, code: str = "bad_request", details=None):
        super().__init__(message)
        self.message = message
        self.status = status
        self.code = code
        self.details = details

    def to_dict(self):
        body = {"code": self.code, "message": self.message}
        if self.details is not None:
            body["details"] = self.details
        return {"error": body}


def register_error_handlers(app: Flask):
    @app.errorhandler(APIError)
    def _api_error(err: APIError):
        return jsonify(err.to_dict()), err.status

    @app.errorhandler(ValidationError)
    def _validation_error(err: ValidationError):
        return jsonify({"error": {"code": "validation_error", "message": "Invalid payload", "details": err.messages}}), 422

    @app.errorhandler(HTTPException)
    def _http_error(err: HTTPException):
        return jsonify({"error": {"code": err.name.lower().replace(" ", "_"), "message": err.description}}), err.code

    @app.errorhandler(Exception)
    def _unhandled(err: Exception):
        app.logger.exception("Unhandled exception")
        return jsonify({"error": {"code": "internal_error", "message": "Internal server error"}}), 500
