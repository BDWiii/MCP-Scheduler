import asyncio
from agents import mcp_agent


def main():
    ######
    Input = "I want to schedule an event for today at 6 PM that will last 2 hours, name it Potato."
    ######

    asyncio.run(mcp_agent.mcp_tools_node(Input))


if __name__ == "__main__":
    main()
