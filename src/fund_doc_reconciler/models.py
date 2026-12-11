"""Data models for the synthetic fund ledger (the source of truth).

All money is stored as integer cents (e.g. $1,234.56 -> 123456).
Integers never have floating-point rounding errors, so totals always tie exactly.
"""

from datetime import date
from enum import Enum

from pydantic import BaseModel, Field

Cents = int  # money in cents; a type alias that documents intent


class InvestorType(str, Enum):
    INDIVIDUAL = "individual"
    INSTITUTION = "institution"
    FUND_OF_FUNDS = "fund_of_funds"


class ContactRole(str, Enum):
    PRIMARY = "primary"
    FINANCE = "finance"
    LEGAL = "legal"


class EventType(str, Enum):
    CAPITAL_CALL = "capital_call"
    DISTRIBUTION = "distribution"


class Fund(BaseModel):
    """One row: the fund itself."""

    fund_id: str
    manager_name: str  # e.g. "SWB Ventures"
    fund_name: str  # e.g. "SWB Fund I, LP"
    vintage_year: int
    total_commitments: Cents
    management_fee_rate: float  # annual rate on commitments, e.g. 0.02
    fiscal_year_end: str  # "12-31"
    close_date: date  # single close: every LP is admitted on this date


class Investor(BaseModel):
    """One row per LP."""

    investor_id: str  # "001" ... "050"
    legal_name: str
    investor_type: InvestorType
    commitment: Cents
    commitment_pct: float  # share of total commitments, 0-1
    admission_date: date


class Contact(BaseModel):
    """CRM contact; used to check that each document goes to the right people."""

    contact_id: str
    investor_id: str
    name: str
    email: str
    role: ContactRole
    receives_capital_calls: bool
    receives_statements: bool


class CapitalEvent(BaseModel):
    """One capital call or distribution for the whole fund."""

    event_id: str
    event_type: EventType
    notice_date: date
    due_date: date
    total_amount: Cents = Field(gt=0)
    purpose: str  # e.g. "investments", "management fees", "fund expenses"


class Allocation(BaseModel):
    """One LP's share of one capital event (source data for a capital call notice)."""

    event_id: str
    investor_id: str
    amount: Cents
    pct_of_event: float
    cumulative_contributed: Cents  # after this event
    unfunded_after: Cents  # commitment - cumulative_contributed


class CapitalAccount(BaseModel):
    """One LP, one quarter (source data for a capital account statement)."""

    investor_id: str
    period_end: date
    beginning_balance: Cents
    contributions: Cents
    distributions: Cents  # stored as a positive number; reduces the balance
    management_fees: Cents  # positive number; reduces the balance
    fund_expenses: Cents  # positive number; reduces the balance
    net_gain_loss: Cents  # can be negative
    ending_balance: Cents
    commitment: Cents
    unfunded_commitment: Cents

    def rolls_forward(self) -> bool:
        """True if beginning + activity = ending, to the cent."""
        expected = (
            self.beginning_balance
            + self.contributions
            - self.distributions
            - self.management_fees
            - self.fund_expenses
            + self.net_gain_loss
        )
        return expected == self.ending_balance
