class AccountState:
    def __init__(self):
        self.accounts = {}

    def get_balance(self, address):
        return self.accounts.get(address, {}).get('balance', 0)

    def get_nonce(self, address):
        return self.accounts.get(address, {}).get('nonce', 0)

    def set_account(self, address, balance, nonce):
        self.accounts[address] = {'balance': balance, 'nonce': nonce}

    def apply_tx(self, tx):
        sender = tx.sender
        recipient = tx.recipient
        amount = tx.amount
        nonce = tx.nonce
        # Check sender exists
        if sender not in self.accounts:
            return False, 'Sender not found'
        # Check balance
        if self.accounts[sender]['balance'] < amount:
            return False, 'Insufficient balance'
        # Check nonce
        if self.accounts[sender]['nonce'] != nonce:
            return False, 'Invalid nonce'
        # Apply transaction
        self.accounts[sender]['balance'] -= amount
        self.accounts[sender]['nonce'] += 1
        if recipient:
            if recipient not in self.accounts:
                self.accounts[recipient] = {'balance': 0, 'nonce': 0}
            self.accounts[recipient]['balance'] += amount
        return True, ''
