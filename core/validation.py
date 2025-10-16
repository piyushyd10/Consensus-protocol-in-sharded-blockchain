from typing import Tuple
from core.transaction import Transaction


def validate_transaction(tx: Transaction) -> Tuple[bool, str]:
    if not isinstance(tx, Transaction):
        return False, 'not a Transaction'
    if tx.sender is None:
        return False, 'missing sender'
    if tx.recipient is None and tx.sender != 'Beacon':
        return False, 'missing recipient'
    if tx.amount is not None and (not isinstance(tx.amount, (int, float)) or tx.amount < 0):
        return False, 'invalid amount'
    # signature presence is required for non-beacon transactions
    if tx.sender != 'Beacon' and not tx.signature:
        return False, 'missing signature'
    # Optional: could verify signature here but we keep validation separate
    return True, ''


def validate_block_transactions(transactions) -> Tuple[bool, str]:
    for tx in transactions:
        ok, err = validate_transaction(tx)
        if not ok:
            return False, f'invalid transaction: {err}'
    return True, ''
