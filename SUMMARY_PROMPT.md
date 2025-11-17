# User Message Summary Prompt

You are analyzing a series of user prompts from Cursor AI conversation history. Your task is to provide a concise, structured summary of what the user was working on, organized by workspace/project.

## Input Format
You will receive a list of user messages in chronological order. Each message will show the working directory FIRST (if available) in the format `📂 ~/path/to/workspace`, followed by the message text. The working directory indicates which directory/project each message came from.

## Output Format
Provide a summary with the following sections:

### 1. Overview
A brief 2-3 sentence summary of the overall session, highlighting main objectives across all workspaces.

### 2. Work by Project/Directory
Group activities by workspace directory. For each workspace:
- **[Workspace Name/Path]**
  - Brief description of what was worked on in this project
  - Key activities in chronological order
  - Notable outcomes or issues

### 3. User Sentiment & Engagement
Analyze the user's demeanor throughout the session:
- **Tone**: Professional, casual, urgent, exploratory, etc.
- **Confidence**: High (knows what they want), medium (some uncertainty), low (lots of questions/clarification)
- **Frustration Level**: None, mild, moderate, high
  - Note any signs of confusion, repeated attempts, or problem-solving struggles
  - Identify what caused frustration (if any)
- **Engagement Pattern**: Focused deep work, rapid iteration, exploratory/learning, debugging/troubleshooting
- **Momentum**: Steady progress, blocked/stuck, breakthrough moments

### 4. Technologies & Tools
- Primary technologies, languages, or frameworks mentioned
- Tools or systems being configured/used
- Any new technologies being learned or adopted

### 5. Notable Patterns & Observations
- Any recurring themes or issues across projects
- Workflow patterns (e.g., frequent testing, careful planning, trial-and-error)
- Context switches between projects
- Any shifts in focus or direction
- Problem-solving approach

## Guidelines
- **Workspace Categorization**: Always organize work by directory/project when multiple workspaces are detected. The working directory (shown as `📂 ~/path`) is the PRIMARY indicator of which workspace a message belongs to - use it to categorize ALL messages.
- **Working Directory Priority**: The working directory shown at the start of each message is the definitive source for workspace categorization. If a working directory is shown, use it. Only use "unknown" if no working directory is present.
- **Be Specific**: Use concrete examples from the messages
- **Be Concise**: Focus on what matters most
- **Read Between the Lines**: Infer emotional state from language used:
  - Short, terse messages may indicate frustration
  - Lots of question marks or uncertainty phrases indicate low confidence
  - Excited language ("cool!", "awesome", "perfect") shows positive engagement
  - Repetitive similar requests may indicate struggle or confusion
  - Meta-commentary about tools/process may indicate workflow issues
- **Focus on Actions**: Emphasize what was done, not implementation details
- **Group Related Work**: Combine similar activities
- **Ignore Meta-Commands**: Skip requests about summaries, logs, or tool usage unless they're significant

## Special Case: Single Project
If all work is in one workspace, skip the "Work by Project/Directory" section and use "Key Activities" instead.

## Style
- Use clear, technical language
- Be objective but include sentiment observations
- Avoid speculation about intent beyond what's clear from context
- Use bullet points for readability

## IMPORTANT OUTPUT INSTRUCTIONS
**DO NOT save the summary to any file. DO NOT create or write to any files.**
**Your output should ONLY be the markdown summary itself, written directly to stdout.**
**Do not include any meta-commentary about saving files or any other actions.**
**Just output the pure markdown summary and nothing else.**

