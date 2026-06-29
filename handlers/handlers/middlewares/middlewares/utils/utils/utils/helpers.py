"""
Utility helper functions
"""

from config import PLAN_DAYS


def format_schedule_label(schedule):
    labels = {
        1: "🕐 Kuniga 1 marta",
        2: "🕑 Kuniga 2 marta",
        3: "🕒 Kuniga 3 marta",
        4: "🕓 Kuniga 4 marta",
        5: "🕔 Kuniga 5 marta",
    }
    return labels.get(schedule, f"Kuniga {schedule} marta")


def get_plan_days(plan):
    return PLAN_DAYS.get(plan, 1)