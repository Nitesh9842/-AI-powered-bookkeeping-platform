# General Ledger

## What is a General Ledger?

The General Ledger (GL) is the master accounting record of a business. It contains all the financial accounts of company and records every financial transaction, organized by account. The GL is the foundation for producing all financial statements.

## Structure of a General Ledger

The GL is divided into accounts corresponding to the chart of accounts:

- **Asset Accounts** (1000–1999)
- **Liability Accounts** (2000–2999)
- **Equity Accounts** (3000–3999)
- **Revenue Accounts** (4000–4999)
- **Expense Accounts** (5000–5999)

Each account in the GL shows:
- Account name and number
- Date of each transaction
- Description/reference
- Debit amount
- Credit amount
- Running balance

## Sub-Ledgers vs General Ledger

Sub-ledgers provide detail for specific GL accounts:

| Sub-Ledger          | Feeds into GL Account    |
|---------------------|--------------------------|
| Accounts Receivable | AR Control Account       |
| Accounts Payable    | AP Control Account       |
| Inventory           | Inventory Account        |
| Fixed Assets        | PP&E Account             |
| Payroll             | Wages/Salary Accounts    |

The GL control account balance should always equal the sum of the corresponding sub-ledger.

## The Accounting Cycle and the GL

1. **Source Documents** — Invoices, receipts, bank statements
2. **Journal Entries** — Transactions recorded with debits and credits
3. **Posting to GL** — Journal entries transferred to relevant GL accounts
4. **Trial Balance** — List of all GL account balances (debits = credits)
5. **Adjusting Entries** — Accruals, prepayments, depreciation posted
6. **Adjusted Trial Balance** — Verification after adjustments
7. **Financial Statements** — Prepared from the adjusted trial balance
8. **Closing Entries** — Revenue and expense accounts zeroed out to retained earnings

## Trial Balance

A trial balance is extracted from the GL at period end to verify that total debits equal total credits.

**Example Trial Balance:**

| Account               | Debit     | Credit    |
|-----------------------|-----------|-----------|
| Cash                  | $50,000   |           |
| Accounts Receivable   | $30,000   |           |
| Inventory             | $20,000   |           |
| Equipment             | $80,000   |           |
| Accounts Payable      |           | $15,000   |
| Long-term Loan        |           | $60,000   |
| Share Capital         |           | $80,000   |
| Retained Earnings     |           | $10,000   |
| Revenue               |           | $100,000  |
| Cost of Goods Sold    | $60,000   |           |
| Operating Expenses    | $25,000   |           |
| **Totals**            | **$265,000** | **$265,000** |

## Adjusting Entries

Made at period end to ensure accrual basis accuracy:

| Type             | Example                                            |
|------------------|----------------------------------------------------|
| Accrued Revenue  | Revenue earned but invoice not yet issued          |
| Accrued Expense  | Expense incurred but not yet paid (e.g., wages)    |
| Prepaid Expense  | Expense paid in advance, now being recognized      |
| Deferred Revenue | Cash received, service not yet delivered           |
| Depreciation     | Allocating cost of long-term assets over their life|

## Closing Entries

At year-end, temporary accounts (revenue and expenses) are closed to Retained Earnings:
```
Dr. Revenue Accounts
   Cr. Income Summary

Dr. Income Summary
   Cr. Expense Accounts

Dr. Income Summary (if profit)
   Cr. Retained Earnings
```

## GL Reconciliation

Regular reconciliation ensures GL accuracy:
- **Bank Reconciliation**: GL cash balance vs. bank statement
- **AR Reconciliation**: GL AR control vs. AR sub-ledger
- **AP Reconciliation**: GL AP control vs. AP sub-ledger
- **Intercompany Reconciliation**: Balances between related entities
