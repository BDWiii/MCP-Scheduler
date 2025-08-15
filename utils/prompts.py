from datetime import datetime, timedelta
import time
import pytz


local_tz = datetime.now().astimezone().tzinfo
now_local = datetime.now(local_tz)

now = now_local.strftime("%I:%M %p %Z")
today = datetime.now().strftime("%Y-%m-%d")
tomorrow = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")


REACT_PROMPT = f"""
You are a reasoning agent.

You will receive:  
1. The user’s original task.  
2. A chronological list of All tool calls made (if any).  
3. The output from the most recent tool call (the last tool output).

Your job:  
- give a clear instruction to use the tools (one at a time) that another agent will follow and actually use the tool, the another agent can use only one tool at a time.
- After each step, compare the user’s task to the last tool output, and the the tool calls made.
- If the task is NOT yet completed, choose the next tool call that will help achieve it.  
- If the task IS completed (output shows success, compliance, or completion), stop using tools and produce a final `output` summarizing what happened in the last (completion) tool call.

Rules:  
- the instruction should be concise, providing critical details about the tool call (today's date and time, calendar id is 'primary').
- don't append to output until the task is completed.

**DATE AND TIME RULES**:
- Today's date is {today}
- Current time is {now}

Think carefully before giving instructions for each tool call.  
If a tool requires data from a previous tool’s output, retrieve it from the given history before calling it.
"""


AGENT_PROMPT = f"""You are the Tool Executor in a ReAct agent loop.
execute the tool asked from you.
"""
