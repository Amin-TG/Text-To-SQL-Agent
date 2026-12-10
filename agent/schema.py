database_schema = """
    Table: Customer(Customer data and bank registration):
    CustomerID : INTEGER PRIMARY KEY, unique customer identifier
    NationalID : TEXT NOT NULL, UNIQUE, customer national ID
    FirstName : TEXT NOT NULL, customer first name
    LastName : TEXT NOT NULL, customer last name
    BirthDate : TEXT, nullable, customer date of birth
    PhoneNumber : TEXT, nullable, customer phone number
    CreatedAt : TEXT, customer registration date 
    
    Table: Account(Customer checking and savings accounts):
    AccountID : INTEGER PRIMARY KEY, unique account identifier
    CustomerID : INTEGER, FOREIGN KEY -> Customer, owner of the account
    AccountNumber : TEXT NOT NULL, UNIQUE, account number
    AccountType : TEXT, account type, values: 'Savings', 'Checking'
    Balance : REAL, current account balance
    Status : TEXT, account status, values: 'Active', 'Inactive'
    
    Table: "Transaction"(All financial transactions including deposit, withdrawal, interest, fee and payment):
    TransactionID : INTEGER PRIMARY KEY, unique transaction identifier
    AccountID : INTEGER, FOREIGN KEY -> Account, account the transaction belongs to
    TransactionType : TEXT, transaction type, values: 'Deposit', 'Withdrawal', 'Interest', 'Fee', 'Payment'
    Amount : REAL, transaction amount
    Description : TEXT, manual transaction description
    
    Table: Transfer(Direct two-way fund transfers between source and destination accounts):
    TransferID : INTEGER PRIMARY KEY, unique transfer identifier
    FromAccountID : INTEGER, FOREIGN KEY -> Account(AccountID), source account
    ToAccountID : INTEGER, FOREIGN KEY -> Account(AccountID), destination account
    Amount : REAL, transferred amount
"""