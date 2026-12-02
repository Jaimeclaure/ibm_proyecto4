"""REST endpoints for customer accounts."""

from flask import Blueprint, jsonify, request
from sqlalchemy.exc import IntegrityError

from service import db
from service.models import Account

accounts = Blueprint("accounts", __name__, url_prefix="/api/accounts")


def _request_data():
    if not request.is_json:
        return None, (jsonify(error="Content-Type must be application/json."), 400)
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return None, (jsonify(error="Request body must be a JSON object."), 400)
    return data, None


def _validation_error(error):
    db.session.rollback()
    return jsonify(error=str(error)), 400


def _conflict_error():
    db.session.rollback()
    return jsonify(error="An account with that email already exists."), 409


@accounts.post("")
def create_account():
    data, error_response = _request_data()
    if error_response:
        return error_response
    try:
        account = Account.create(data)
    except ValueError as error:
        return _validation_error(error)
    except IntegrityError:
        return _conflict_error()
    return jsonify(account.serialize()), 201


@accounts.get("")
def list_accounts():
    results = db.session.execute(
        db.select(Account).order_by(Account.id)
    ).scalars()
    return jsonify([account.serialize() for account in results]), 200


@accounts.get("/<int:account_id>")
def get_account(account_id):
    account = Account.read(account_id)
    if account is None:
        return jsonify(error="Account not found."), 404
    return jsonify(account.serialize()), 200


@accounts.put("/<int:account_id>")
def update_account(account_id):
    data, error_response = _request_data()
    if error_response:
        return error_response
    account = Account.read(account_id)
    if account is None:
        return jsonify(error="Account not found."), 404
    try:
        account.update(data)
    except ValueError as error:
        return _validation_error(error)
    except IntegrityError:
        return _conflict_error()
    return jsonify(account.serialize()), 200


@accounts.delete("/<int:account_id>")
def delete_account(account_id):
    account = Account.read(account_id)
    if account is None:
        return jsonify(error="Account not found."), 404
    account.delete()
    return "", 204
