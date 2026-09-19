# Stores the current conversation state

"""
Conversation Manager

This file keeps track of the current conversation
between the user and the AI.
"""

conversation_state = {
    "active_task": None,
    "step": None,
    "data": {}
}


def start_task(task_name):
    """
    Starts a new task.
    """

    conversation_state["active_task"] = task_name
    conversation_state["step"] = None
    conversation_state["data"] = {}


def set_step(step_name):
    """
    Updates the current conversation step.
    """

    conversation_state["step"] = step_name


def save_data(key, value):
    """
    Saves information collected from the user.
    """

    conversation_state["data"][key] = value


def get_data(key):
    """
    Returns saved information.
    """

    return conversation_state["data"].get(key)


def reset_state():
    """
    Clears the current conversation.
    """

    conversation_state["active_task"] = None
    conversation_state["step"] = None
    conversation_state["data"] = {}