from typing import Tuple
from core.transaction import Transaction
from core.state import AccountState

def validate_transaction(tx: Transaction, state: AccountState) -> Tuple[bool, str]:
    if not isinstance(tx, Transaction):
        return False, 'not a Transaction'
    if tx.sender is None:
        return False, 'missing sender'
    if tx.recipient is None and tx.sender != 'Beacon':
        return False, 'missing recipient'
    if tx.amount is not None and (not isinstance(tx.amount, (int, float)) or tx.amount < 0):
        return False, 'invalid amount'
    if tx.sender != 'Beacon' and not tx.signature:
        return False, 'missing signature'
    if tx.sender != 'Beacon':
        # Check balance and nonce
        if state.get_balance(tx.sender) < tx.amount:
            return False, 'insufficient balance'
        if state.get_nonce(tx.sender) != tx.nonce:
            return False, 'invalid nonce'
    return True, ''

def validate_block_transactions(transactions, state: AccountState) -> Tuple[bool, str]:
    for tx in transactions:
        ok, err = validate_transaction(tx, state)
        if not ok:
            return False, f'invalid transaction: {err}'
    return True, ''
