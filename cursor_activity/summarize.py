"""
AI-powered summarization of conversation history using cursor-agent.
"""

import os
import sys
import subprocess
import tempfile
from pathlib import Path
from .utils import Colors
from .db import get_workspace_for_bubble


def summarize_messages(bubbles, conn, include_responses=False):
    """Use cursor-agent to summarize messages, grouped by workspace
    
    Args:
        bubbles: List of bubble messages
        conn: Database connection
        include_responses: If True, include both user messages and assistant responses
    """
    if os.environ.get('DEBUG'):
        print(f"[DEBUG] summarize_messages called with {len(bubbles)} bubbles, include_responses={include_responses}")
    
    # Get the directory where the package is located
    # SUMMARY_PROMPT.md should be in the parent directory (workspace root)
    package_dir = Path(__file__).parent
    prompt_file = package_dir.parent / "SUMMARY_PROMPT.md"
    
    if not prompt_file.exists():
        print(f"Error: {prompt_file} not found", file=sys.stderr)
        return None
    
    if os.environ.get('DEBUG'):
        print(f"[DEBUG] Found prompt file: {prompt_file}")
    
    # Read the prompt template
    with open(prompt_file, 'r') as f:
        prompt_template = f.read()
    
    if os.environ.get('DEBUG'):
        print(f"[DEBUG] Read prompt template, {len(prompt_template)} chars")
    
    # Group messages by workspace
    workspaces = {}  # workspace_path -> list of (index, message_text_with_cwd)
    
    for i, bubble in enumerate(bubbles, 1):
        # Filter based on include_responses flag
        is_user_message = bubble['type'] == 1 and bubble['text']
        is_assistant_message = bubble['type'] == 2 and bubble['text']
        
        if not (is_user_message or (include_responses and is_assistant_message)):
            continue
        
        if os.environ.get('DEBUG') and i % 10 == 1:  # Print every 10th message
            print(f"[DEBUG] Processing bubble {i}/{len(bubbles)}")
        
        # Get workspace from messageRequestContext (skip last_terminal_cwd)
        cwd = get_workspace_for_bubble(bubble, conn)
        
        # Use the actual workspace path we found, or 'unknown'
        workspace_key = cwd if cwd else 'unknown'
        
        # Format message with workspace prefix and type indicator
        message_type = "USER" if bubble['type'] == 1 else "ASSISTANT"
        if cwd:
            cwd_path = Path(cwd)
            short_cwd = '/'.join(cwd_path.parts[-3:]) if len(cwd_path.parts) > 3 else cwd
            if include_responses:
                formatted_message = f"📂 ~/{short_cwd}\n{message_type}: {bubble['text']}"
            else:
                formatted_message = f"📂 ~/{short_cwd}\n\n{bubble['text']}"
        else:
            if include_responses:
                formatted_message = f"{message_type}: {bubble['text']}"
            else:
                formatted_message = bubble['text']
        
        if workspace_key not in workspaces:
            workspaces[workspace_key] = []
        workspaces[workspace_key].append((i, formatted_message))
    
    if os.environ.get('DEBUG'):
        print(f"[DEBUG] Grouped into {len(workspaces)} workspace(s)")
        for ws, msgs in workspaces.items():
            print(f"[DEBUG]   {ws}: {len(msgs)} messages")
    
    if not workspaces:
        msg = "No messages to summarize." if include_responses else "No user messages to summarize."
        print(msg, file=sys.stderr)
        return None
    
    # Generate summaries for each workspace
    workspace_summaries = []
    
    print(f"\n{Colors.CYAN}Generating summaries with cursor-agent...{Colors.RESET}")
    msg_type = "user and assistant messages" if include_responses else "user messages"
    print(f"Found {len(workspaces)} workspace(s) with {msg_type}\n")
    
    for workspace_path, messages in sorted(workspaces.items()):
        if workspace_path == 'unknown':
            workspace_name = "Unknown Workspace"
            display_path = "unknown"
        else:
            workspace_name = Path(workspace_path).name or workspace_path
            # Format path nicely for display
            cwd_path = Path(workspace_path)
            display_path = '/'.join(cwd_path.parts[-3:]) if len(cwd_path.parts) > 3 else workspace_path
        
        print(f"  Summarizing 📂 ~/{display_path} ({len(messages)} messages)")
        
        # Format messages for this workspace
        message_list = "\n\n".join(f"{idx}. {text}" for idx, text in messages)
        
        # Create workspace-specific prompt
        # Use full path for workspace_path, but show nicely formatted
        if workspace_path == 'unknown':
            workspace_header = "**Unknown Workspace**"
        else:
            workspace_header = f"**{workspace_path}**"
        
        messages_header = "## Conversation from this Workspace (User & Assistant)" if include_responses else "## User Messages from this Workspace"
        
        workspace_prompt = f"""# Workspace Summary

Analyzing messages from: {workspace_header}

{prompt_template}

{messages_header}

{message_list}
"""
        
        # Write to temporary file
        with tempfile.NamedTemporaryFile(mode='w', suffix='.md', delete=False) as f:
            temp_file = f.name
            f.write(workspace_prompt)
        
        # Show what we're doing
        print(f"    Calling cursor-agent with {len(workspace_prompt)} chars...")
        if os.environ.get('DEBUG'):
            print(f"    [DEBUG] Temp file: {temp_file}")
            print(f"    [DEBUG] You can inspect it with: cat {temp_file}")
        
        try:
            # Call cursor-agent with a shorter timeout for faster failure
            result = subprocess.run(
                ['cursor-agent', temp_file],
                capture_output=True,
                text=True,
                timeout=60  # Reduced from 120 to 60 seconds
            )
            
            if os.environ.get('DEBUG'):
                print(f"    [DEBUG] cursor-agent returned code {result.returncode}")
            
            if result.returncode == 0:
                workspace_summaries.append({
                    'path': workspace_path,
                    'name': workspace_name,
                    'message_count': len(messages),
                    'summary': result.stdout.strip()
                })
            else:
                print(f"    {Colors.RED}Error summarizing {workspace_name}{Colors.RESET}", file=sys.stderr)
                if result.stderr:
                    print(f"    {result.stderr}", file=sys.stderr)
        except subprocess.TimeoutExpired:
            print(f"    {Colors.RED}Timeout summarizing {workspace_name}{Colors.RESET}", file=sys.stderr)
        except Exception as e:
            print(f"    {Colors.RED}Error: {e}{Colors.RESET}", file=sys.stderr)
        finally:
            # Clean up temp file
            try:
                Path(temp_file).unlink()
            except:
                pass
    
    if not workspace_summaries:
        print("Failed to generate any summaries.", file=sys.stderr)
        return None
    
    # Combine summaries into final report
    print(f"\n{Colors.GREEN}Combining summaries...{Colors.RESET}\n")
    
    final_summary = "# Cursor AI Session Summary\n\n"
    final_summary += f"## Overview\n\nAnalyzed {sum(ws['message_count'] for ws in workspace_summaries)} messages across {len(workspace_summaries)} workspace(s).\n\n"
    
    final_summary += "## Workspaces Covered\n\n"
    for ws in workspace_summaries:
        final_summary += f"- **{ws['name']}**: {ws['path']} ({ws['message_count']} messages)\n"
    
    final_summary += "\n---\n\n"
    
    # Add individual workspace summaries
    for ws in workspace_summaries:
        final_summary += f"## {ws['name']}\n\n"
        final_summary += f"**Path**: `{ws['path']}`  \n"
        final_summary += f"**Messages**: {ws['message_count']}\n\n"
        final_summary += ws['summary']
        final_summary += "\n\n---\n\n"
    
    return final_summary

