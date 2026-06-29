"""
FSM states for multi-step conversations
"""

from aiogram.fsm.state import State, StatesGroup


class PaymentStates(StatesGroup):
    waiting_receipt = State()


class AdStates(StatesGroup):
    waiting_content = State()
    waiting_channel = State()
    waiting_schedule = State()


class AdminStates(StatesGroup):
    waiting_broadcast = State()
    waiting_new_price = State()
    editing_plan = State()
    waiting_card_number = State()
    waiting_card_holder = State()