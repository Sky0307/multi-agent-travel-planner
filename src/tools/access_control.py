"""Tool Access Control Decorator for Agent Permission Management"""
from functools import wraps
from typing import List, Callable


class ToolAccessControl:
    """
    Decorator to enforce access control on tools.
    Only allows specified agents to use certain tools.
    """

    def __init__(self, tool_name: str, allowed_agents: List[str]):
        """
        Initialize access control.

        Args:
            tool_name: Name of the tool being protected
            allowed_agents: List of agent IDs that can access this tool
        """
        self.tool_name = tool_name
        self.allowed_agents = allowed_agents

    def __call__(self, func: Callable):
        """
        Decorator wrapper that checks agent permissions.

        Args:
            func: The tool function to protect

        Returns:
            Wrapped function with access control
        """
        @wraps(func)
        def wrapper(agent_id: str, *args, **kwargs):
            # Check if agent has permission
            if agent_id not in self.allowed_agents:
                raise PermissionError(
                    f"ACCESS DENIED: Agent '{agent_id}' cannot access '{self.tool_name}'. "
                    f"Allowed agents: {', '.join(self.allowed_agents)}"
                )

            # Agent has permission, execute the tool
            return func(*args, **kwargs)

        return wrapper