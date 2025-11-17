#!/usr/bin/env python3
"""
Main CLI interface for cursor-activity.
"""

import sqlite3
import json
import argparse
import sys
import os
from pathlib import Path

from .db import STATE_DB, _extract_workspace_from_context
from .utils import Colors, format_timestamp, parse_timestamp, format_relative_time
from .parser import parse_bubble, parse_tool_former_data
from .display import display_bubble, display_tool_call_full
from .summarize import summarize_messages


def main():
    parser = argparse.ArgumentParser(
        description='Parse Cursor conversation history and tool calls',
        epilog='Examples:\n'
               '  %(prog)s --last 10                         # Last 10 messages\n'
               '  %(prog)s --tools --last 20                 # Last 20 tool calls only\n'
               '  %(prog)s --user-messages --last 10         # Last 10 user prompts\n'
               '  %(prog)s --user-messages-and-responses     # User prompts and responses\n'
               '  %(prog)s --workspace my-project --summarize  # Summarize conversation (user + assistant)\n'
               '  %(prog)s --user-messages --last 50 --summarize  # Summarize last 50 user prompts only\n'
               '  %(prog)s --user-messages --last 20 --summarize --export summary.md  # Summarize and export to file\n'
               '  %(prog)s --workspace my-brand-new-program  # Filter by workspace\n'
               '  %(prog)s --user-messages --workspace cursor-watcher --summarize  # Summarize one workspace\n'
               '  %(prog)s --search "ls -la"                 # Search all content\n'
               '  %(prog)s --tokens                          # Only show messages with tokens\n',
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    
    # Mode selection
    parser.add_argument('--tools', action='store_true', help='Show only tool calls')
    parser.add_argument('--messages', action='store_true', help='Show only messages (no tool calls)')
    parser.add_argument('--user-messages', action='store_true', help='Show only user prompts')
    parser.add_argument('--user-messages-and-responses', action='store_true', help='Show user prompts and assistant responses (clean format)')
    parser.add_argument('--get-workspaces', action='store_true', help='List all unique workspaces found in history')
    
    # Filtering
    parser.add_argument('--last', type=int, default=None, help='Show last N items')
    parser.add_argument('--type', type=int, choices=[1, 2], help='Filter by type (1=user, 2=assistant)')
    parser.add_argument('--tokens', action='store_true', help='Only show entries with token counts')
    parser.add_argument('--skip-empty', action='store_true', help='Skip bubbles with no text, thinking, or tokens')
    parser.add_argument('--search', type=str, help='Search for text in messages or tool calls')
    parser.add_argument('--tool-name', type=str, help='Filter by tool name (e.g., run_terminal_cmd)')
    parser.add_argument('--workspace', type=str, help='Filter by workspace/directory name (e.g., my-brand-new-program)')
    
    # Display options
    parser.add_argument('--verbose', '-v', action='store_true', help='Show full output with all details')
    parser.add_argument('--extremely-verbose', action='store_true', help='Show everything including ROWIDs, bubble IDs, and all metadata')
    parser.add_argument('--summarize', action='store_true', help='Use cursor-agent to summarize messages (with --user-messages: user only, without: user and assistant)')
    parser.add_argument('--export', type=str, metavar='FILE', help='Export summary to markdown file (use with --summarize)')
    
    args = parser.parse_args()
    
    # Show help if no arguments provided
    if len(sys.argv) == 1:
        parser.print_help()
        return 0
    
    if not STATE_DB.exists():
        print(f"Error: Database not found at {STATE_DB}", file=sys.stderr)
        return 1
    
    # Connect to database
    conn = sqlite3.connect(f"file:{STATE_DB}?mode=ro", uri=True)
    cursor = conn.cursor()
    
    # Determine what to show
    show_tools_only = args.tools
    show_user_only = args.user_messages
    show_user_and_responses = args.user_messages_and_responses
    show_messages = not args.tools  # Show messages unless --tools is specified
    show_tools_inline = not args.tools and not args.messages
    
    # If --user-messages is specified, force type=1
    if show_user_only:
        args.type = 1
    
    # If --user-messages-and-responses, don't filter by type but use special display
    if show_user_and_responses:
        args.type = None  # Show both types
    
    # If --summarize is specified without --user-messages, fetch both types
    if args.summarize and not show_user_only:
        args.type = None  # Show both types for summarization
    
    # If --summarize is specified, automatically skip empty messages
    # (since summarize will filter them out anyway)
    if args.summarize and not args.skip_empty:
        args.skip_empty = True
    
    if show_tools_only:
        # Tool calls only mode
        query = """
        SELECT ROWID, key, value
        FROM cursorDiskKV
        WHERE key LIKE 'bubbleId:%'
          AND json_extract(value, '$.toolFormerData') IS NOT NULL
        ORDER BY ROWID DESC
        """
        
        if args.last:
            query += f" LIMIT {args.last * 5}"
        
        cursor.execute(query)
        results = cursor.fetchall()
        
        tool_calls = []
        for rowid, key, value in results:
            try:
                data = json.loads(value)
                tool_former_data = data.get('toolFormerData', {})
                if tool_former_data:
                    tool = parse_tool_former_data(tool_former_data)
                    if not tool:  # Skip error placeholders
                        continue
                    tool['rowid'] = rowid
                    
                    # Apply filters
                    if args.tool_name and tool['name'] != args.tool_name:
                        continue
                    if args.search:
                        search_lower = args.search.lower()
                        searchable = f"{tool['command']} {tool['output']}".lower()
                        if search_lower not in searchable:
                            continue
                    
                    tool_calls.append(tool)
                    
                    if args.last and len(tool_calls) >= args.last:
                        break
            except (json.JSONDecodeError, KeyError):
                continue
        
        conn.close()
        tool_calls.reverse()
        
        # Display tool calls
        print(f"\n{'='*80}")
        print(f"Cursor Tool Call History")
        print(f"Database: {STATE_DB}")
        print(f"Found {len(tool_calls)} tool calls")
        print(f"{'='*80}")
        
        for tool in tool_calls:
            display_tool_call_full(tool, verbose=args.verbose)
        
        print(f"\n{'='*80}")
        print(f"SUMMARY:")
        print(f"  Total tool calls: {len(tool_calls)}")
        
        # Time range
        if tool_calls:
            # Get timestamps from the full data
            cursor = sqlite3.connect(f"file:{STATE_DB}?mode=ro", uri=True)
            cur = cursor.cursor()
            
            first_rowid = tool_calls[0]['rowid']
            last_rowid = tool_calls[-1]['rowid']
            
            cur.execute("SELECT json_extract(value, '$.createdAt') FROM cursorDiskKV WHERE ROWID = ?", (first_rowid,))
            first_ts = cur.fetchone()
            cur.execute("SELECT json_extract(value, '$.createdAt') FROM cursorDiskKV WHERE ROWID = ?", (last_rowid,))
            last_ts = cur.fetchone()
            cursor.close()
            
            if first_ts and first_ts[0]:
                first_dt = parse_timestamp(first_ts[0])
                if first_dt:
                    print(f"  First: {format_timestamp(first_ts[0])} ({format_relative_time(first_dt)})")
            
            if last_ts and last_ts[0]:
                last_dt = parse_timestamp(last_ts[0])
                if last_dt:
                    print(f"  Last:  {format_timestamp(last_ts[0])} ({format_relative_time(last_dt)})")
        
        tool_counts = {}
        for tool in tool_calls:
            tool_counts[tool['name']] = tool_counts.get(tool['name'], 0) + 1
        
        if tool_counts:
            print(f"\n  By tool:")
            for name, count in sorted(tool_counts.items(), key=lambda x: x[1], reverse=True):
                print(f"    {name}: {count}")
        
        print(f"{'='*80}\n")
        
    else:
        # Message/conversation mode
        
        # If workspace filter is specified, pre-filter by finding matching conversation IDs
        conversation_ids = None
        if args.workspace:
            print(f"Finding conversations in workspace '{args.workspace}'...", end='', flush=True)
            conversation_ids = set()
            
            cursor = conn.cursor()
            # Query all messageRequestContext entries
            cursor.execute("SELECT key, value FROM cursorDiskKV WHERE key LIKE 'messageRequestContext:%'")
            contexts = cursor.fetchall()
            
            filter_lower = args.workspace.lower()
            for key, value in contexts:
                if not value:
                    continue
                try:
                    context_data = json.loads(value)
                    workspace = _extract_workspace_from_context(context_data)
                    if workspace:
                        workspace_lower = workspace.lower()
                        workspace_name = Path(workspace).name
                        if filter_lower in workspace_lower or filter_lower in workspace_name.lower():
                            # Extract conversation_id from key: messageRequestContext:{conversation_id}:...
                            parts = key.split(':')
                            if len(parts) >= 2:
                                conversation_ids.add(parts[1])
                except (json.JSONDecodeError, TypeError):
                    continue
            
            print(f"\rFound {len(conversation_ids)} matching conversation(s)                    ")
            
            if not conversation_ids:
                print(f"No conversations found for workspace '{args.workspace}'")
                conn.close()
                return 0
        
        # Build query with conversation filter if applicable
        if conversation_ids:
            # Create a more targeted query
            conv_id_list = "','".join(conversation_ids)
            query = f"""
            SELECT ROWID, key, value
            FROM cursorDiskKV
            WHERE key LIKE 'bubbleId:%'
              AND (key LIKE 'bubbleId:{conv_id_list.split("','")[0]}:%'"""
            for conv_id in list(conversation_ids)[1:]:
                query += f" OR key LIKE 'bubbleId:{conv_id}:%'"
            query += ")\nORDER BY ROWID DESC"
        else:
            query = """
            SELECT ROWID, key, value
            FROM cursorDiskKV
            WHERE key LIKE 'bubbleId:%'
            ORDER BY ROWID DESC
            """
        
        # If user-messages mode, multiply limit to ensure we get enough user messages
        # (since we're filtering to type=1 which is a subset of all messages)
        if args.last:
            if show_user_only or args.summarize:
                # For user-only mode or summarize mode, need much higher multiplier
                # because we're filtering for specific content
                query += f" LIMIT {args.last * 50}"
            else:
                query += f" LIMIT {args.last * 3}"
        
        cursor.execute(query)
        results = cursor.fetchall()
        
        if os.environ.get('DEBUG'):
            print(f"[DEBUG] Retrieved {len(results)} rows from database")
        
        # Show progress bar for large result sets
        show_progress = len(results) > 100 and not os.environ.get('DEBUG')
        if show_progress:
            print(f"Processing {len(results)} messages...", end='', flush=True)
        
        # Cache for workspace lookups to avoid redundant queries
        workspace_cache = {}
        
        bubbles = []
        for idx, (rowid, key, value) in enumerate(results):
            # Progress bar in non-debug mode
            if show_progress and (idx % 100 == 0 or idx == len(results) - 1):
                progress_pct = (idx + 1) * 100 // len(results)
                bar_width = 30
                filled = bar_width * (idx + 1) // len(results)
                bar = '█' * filled + '░' * (bar_width - filled)
                print(f"\rProcessing {len(results)} messages... [{bar}] {progress_pct}% ({idx + 1}/{len(results)}) - Found {len(bubbles)} matches", end='', flush=True)
            
            # Debug mode progress
            if os.environ.get('DEBUG') and idx % 50 == 0:
                print(f"[DEBUG] Processing row {idx}/{len(results)}, found {len(bubbles)} matches")
            
            info = parse_bubble(rowid, key, value)
            if info:
                # Apply filters
                if args.type and info['type'] != args.type:
                    continue
                if args.tokens and (info['input_tokens'] == 0 and info['output_tokens'] == 0):
                    continue
                if args.skip_empty:
                    if not info['text'] and not info['thinking'] and info['input_tokens'] == 0:
                        continue
                # For summarize mode, we need actual text content (not just thinking or tokens)
                if args.summarize:
                    if info['type'] == 1 and not info['text']:  # User message without text
                        continue
                    if info['type'] == 2 and not info['text'] and not show_user_only:  # Assistant message without text (if including responses)
                        continue
                if args.tool_name and (not info['has_tool_call'] or info['tool_call']['name'] != args.tool_name):
                    continue
                if args.search:
                    search_lower = args.search.lower()
                    searchable = f"{info['text']} {info['thinking']}".lower()
                    if info['has_tool_call']:
                        searchable += f" {info['tool_call']['command']} {info['tool_call']['output']}".lower()
                    if search_lower not in searchable:
                        continue
                
                # Workspace filter is already applied at SQL level if conversation_ids was set
                # No need to re-filter here
                
                bubbles.append(info)
                
                if args.last and len(bubbles) >= args.last:
                    break
        
        # Clear progress bar
        if show_progress:
            print(f"\r{' ' * 120}\r", end='', flush=True)  # Clear the line
        
        bubbles.reverse()
        
        # Handle --get-workspaces mode
        if args.get_workspaces:
            print(f"\n{'='*80}")
            print(f"Workspaces Found in History")
            print(f"Database: {STATE_DB}")
            print(f"{'='*80}\n")
            
            cursor = conn.cursor()
            # Query all messageRequestContext entries directly
            cursor.execute("SELECT ROWID, key, value FROM cursorDiskKV WHERE key LIKE 'messageRequestContext:%'")
            contexts = cursor.fetchall()
            total_contexts = len(contexts)
            
            print(f"Analyzing {total_contexts} conversation contexts...", end='', flush=True)
            
            # Group by workspace and collect conversation IDs
            workspaces = {}
            for idx, (rowid, key, value) in enumerate(contexts):
                # Progress indicator
                if idx % 10 == 0 or idx == total_contexts - 1:
                    progress_pct = (idx + 1) * 100 // total_contexts
                    bar_width = 30
                    filled = bar_width * (idx + 1) // total_contexts
                    bar = '█' * filled + '░' * (bar_width - filled)
                    print(f"\rAnalyzing {total_contexts} conversation contexts... [{bar}] {progress_pct}% - Found {len(workspaces)} workspace(s)", end='', flush=True)
                
                if not value:
                    continue
                
                try:
                    context_data = json.loads(value)
                    workspace = _extract_workspace_from_context(context_data)
                    if workspace:
                        # Extract conversation_id to potentially count unique conversations
                        parts = key.split(':')
                        conv_id = parts[1] if len(parts) >= 2 else None
                        
                        if workspace not in workspaces:
                            workspaces[workspace] = {'count': 0, 'conversations': {}}
                        
                        # Store conversation IDs with ROWID as fallback timestamp
                        if conv_id:
                            workspaces[workspace]['conversations'][conv_id] = {'timestamp': None, 'context_rowid': rowid}
                        workspaces[workspace]['count'] += 1
                except (json.JSONDecodeError, TypeError):
                    continue
            
            # Now get timestamps for each conversation
            print(f"\rCollecting timestamps for {sum(len(data['conversations']) for data in workspaces.values())} conversations...", end='', flush=True)
            
            processed = 0
            total_conversations = sum(len(data['conversations']) for data in workspaces.values())
            
            for workspace_path, data in workspaces.items():
                for conv_id, conv_data in list(data['conversations'].items()):
                    processed += 1
                    if processed % 10 == 0:
                        print(f"\rCollecting timestamps... {processed}/{total_conversations}", end='', flush=True)
                    
                    # Check if this conversation has any bubbles
                    cursor.execute("""
                        SELECT COUNT(*) FROM cursorDiskKV 
                        WHERE key LIKE ? 
                    """, (f"bubbleId:{conv_id}:%",))
                    
                    bubble_count = cursor.fetchone()[0]
                    if bubble_count == 0:
                        # No bubbles - this conversation never happened, remove it
                        del data['conversations'][conv_id]
                        data['count'] -= 1
                        continue
                    
                    # Find the first bubble in this conversation with a timestamp
                    cursor.execute("""
                        SELECT value FROM cursorDiskKV 
                        WHERE key LIKE ? 
                        ORDER BY ROWID ASC 
                        LIMIT 10
                    """, (f"bubbleId:{conv_id}:%",))
                    
                    results = cursor.fetchall()
                    for result in results:
                        if result and result[0]:
                            try:
                                bubble_data = json.loads(result[0])
                                timestamp = bubble_data.get('createdAt')
                                if timestamp:
                                    conv_data['timestamp'] = timestamp
                                    break
                            except (json.JSONDecodeError, TypeError):
                                pass
                    
                    # If no timestamp found in bubbles, use nearby ROWID to estimate
                    if not conv_data['timestamp'] and conv_data['context_rowid']:
                        # Find a bubble near this ROWID with a timestamp
                        context_rowid = conv_data['context_rowid']
                        cursor.execute("""
                            SELECT value FROM cursorDiskKV 
                            WHERE key LIKE 'bubbleId:%'
                            AND ROWID >= ? AND ROWID <= ?
                            ORDER BY ABS(ROWID - ?) ASC
                            LIMIT 50
                        """, (context_rowid - 5000, context_rowid + 5000, context_rowid))
                        
                        nearby_results = cursor.fetchall()
                        for result in nearby_results:
                            if result and result[0]:
                                try:
                                    bubble_data = json.loads(result[0])
                                    timestamp = bubble_data.get('createdAt')
                                    if timestamp:
                                        conv_data['timestamp'] = timestamp
                                        conv_data['estimated'] = True
                                        break
                                except (json.JSONDecodeError, TypeError):
                                    pass
            
            # Clear progress line
            print(f"\r{' ' * 120}\r", end='', flush=True)
            
            conn.close()
            
            # Filter out workspaces with no actual conversations
            workspaces = {ws: data for ws, data in workspaces.items() if len(data['conversations']) > 0}
            
            # Sort by oldest date first (or by name if no dates available)
            def get_sort_key(item):
                workspace_path, data = item
                timestamps = [conv_data.get('timestamp') for conv_data in data['conversations'].values() if conv_data.get('timestamp')]
                if timestamps:
                    # Return the oldest timestamp for this workspace
                    return (0, min(timestamps))  # 0 = has timestamp, sort by earliest
                else:
                    # No timestamps, sort these last by name
                    return (1, workspace_path)  # 1 = no timestamp, sort by path
            
            sorted_workspaces = sorted(workspaces.items(), key=get_sort_key)
            
            if not sorted_workspaces:
                print("No workspaces found.")
                return 0
            
            print(f"Found {len(sorted_workspaces)} unique workspace(s):\n")
            
            for workspace_path, data in sorted_workspaces:
                # Format path nicely
                cwd_path = Path(workspace_path)
                workspace_name = cwd_path.name
                short_path = '/'.join(cwd_path.parts[-3:]) if len(cwd_path.parts) > 3 else workspace_path
                
                # Get first and last timestamps
                timestamps = []
                for conv_data in data['conversations'].values():
                    if conv_data.get('timestamp'):
                        timestamps.append(conv_data['timestamp'])
                
                first_date = None
                last_date = None
                has_estimated = any(conv_data.get('estimated') for conv_data in data['conversations'].values())
                
                if timestamps:
                    timestamps.sort()
                    first_dt = parse_timestamp(timestamps[0])
                    last_dt = parse_timestamp(timestamps[-1])
                    
                    if first_dt:
                        first_date = first_dt.strftime('%Y-%m-%d')
                    if last_dt:
                        last_date = last_dt.strftime('%Y-%m-%d')
                
                print(f"  📂 ~/{short_path}")
                print(f"     {Colors.DIM}Name:{Colors.RESET} {workspace_name}")
                print(f"     {Colors.DIM}Conversations:{Colors.RESET} {len(data['conversations'])}")
                if first_date and last_date:
                    date_suffix = " (estimated)" if has_estimated else ""
                    if first_date == last_date:
                        print(f"     {Colors.DIM}Date:{Colors.RESET} {first_date}{date_suffix}")
                    else:
                        print(f"     {Colors.DIM}First:{Colors.RESET} {first_date}  {Colors.DIM}Last:{Colors.RESET} {last_date}{date_suffix}")
                else:
                    # No timestamps found - these are very old conversations
                    print(f"     {Colors.DIM}Date:{Colors.RESET} (unavailable - very old conversation)")
                print(f"     {Colors.DIM}Full path:{Colors.RESET} {workspace_path}")
                print()
            
            print(f"{'='*80}")
            print(f"Total: {len(sorted_workspaces)} workspace(s), {sum(len(d['conversations']) for _, d in sorted_workspaces)} conversations")
            print(f"{'='*80}\n")
            
            return 0
        
        if os.environ.get('DEBUG'):
            print(f"[DEBUG] Collected {len(bubbles)} bubbles after filtering")
            if args.workspace:
                print(f"[DEBUG] Workspace filter: {args.workspace}")
        
        # Handle summarize mode
        if args.summarize:
            if os.environ.get('DEBUG'):
                print(f"[DEBUG] Starting summarize_messages with {len(bubbles)} bubbles, user_messages={args.user_messages}")
            
            # Debug: show how many bubbles with text we have
            bubbles_with_text = sum(1 for b in bubbles if b['text'])
            if bubbles_with_text < len(bubbles):
                print(f"{Colors.YELLOW}Note: Collected {len(bubbles)} messages, but only {bubbles_with_text} have text content to summarize.{Colors.RESET}\n", file=sys.stderr)
            
            # If --user-messages was specified, only summarize user messages
            # Otherwise, include both user and assistant messages
            include_responses = not args.user_messages
            
            summary = summarize_messages(bubbles, conn, include_responses=include_responses)
            if summary:
                # Always display summary to screen
                print(f"\n{'='*80}")
                print(f"SUMMARY")
                print(f"{'='*80}\n")
                print(summary)
                print(f"\n{'='*80}\n")
                
                # Export to file if requested
                if args.export:
                    export_path = Path(args.export)
                    try:
                        with open(export_path, 'w') as f:
                            f.write(summary)
                        print(f"{Colors.GREEN}✓ Summary exported to: {export_path}{Colors.RESET}\n")
                    except Exception as e:
                        print(f"{Colors.RED}Error exporting summary: {e}{Colors.RESET}\n", file=sys.stderr)
                else:
                    # Show helpful hint about exporting
                    # Reconstruct the command that was run
                    cmd_parts = [arg for arg in sys.argv[1:]]
                    cmd_str = ' '.join(cmd_parts)
                    print(f"{Colors.DIM}💾 To export this summary to a file, run:{Colors.RESET}")
                    print(f"   {Colors.CYAN}python3 cursor_activity {cmd_str} --export summary_file.md{Colors.RESET}\n")
            conn.close()
            return 0
        
        # Display bubbles
        print(f"\n{'='*80}")
        if show_user_only:
            print(f"Cursor User Prompts")
        elif show_user_and_responses:
            print(f"Cursor Conversation (User & Assistant)")
        else:
            print(f"Cursor Conversation History")
        print(f"Database: {STATE_DB}")
        print(f"Found {len(bubbles)} messages")
        print(f"{'='*80}")
        
        # Skip header for user-only or user-and-responses non-verbose mode
        if (show_user_only or show_user_and_responses) and not args.verbose:
            print()  # Just a blank line
        
        for bubble in bubbles:
            display_bubble(bubble, verbose=args.verbose, show_tools=show_tools_inline, 
                         user_messages_only=show_user_only, user_and_responses_only=show_user_and_responses,
                         extremely_verbose=args.extremely_verbose, conn=conn)
        
        # Close connection after displaying all bubbles
        conn.close()
        
        # Skip summary for user-only or user-and-responses non-verbose mode
        if (show_user_only or show_user_and_responses) and not args.verbose:
            return 0
        
        print(f"\n{'='*80}")
        print(f"SUMMARY:")
        print(f"  Total messages: {len(bubbles)}")
        
        # Time range - find first and last messages with valid timestamps
        if bubbles:
            print()  # Add blank line before timestamps
            
            # Find first message with valid timestamp
            first_dt = None
            first_created_at = None
            for b in bubbles:
                dt = parse_timestamp(b.get('created_at', ''))
                if dt:
                    first_dt = dt
                    first_created_at = b['created_at']
                    break
            
            # Find last message with valid timestamp (search backwards)
            last_dt = None
            last_created_at = None
            for b in reversed(bubbles):
                dt = parse_timestamp(b.get('created_at', ''))
                if dt:
                    last_dt = dt
                    last_created_at = b['created_at']
                    break
            
            if first_dt and first_created_at:
                print(f"  First: {first_created_at} ({format_relative_time(first_dt)})")
            if last_dt and last_created_at:
                print(f"  Last:  {last_created_at} ({format_relative_time(last_dt)})")
        
        user_count = sum(1 for b in bubbles if b['type'] == 1)
        assistant_count = sum(1 for b in bubbles if b['type'] == 2)
        tool_count = sum(1 for b in bubbles if b['has_tool_call'])
        
        print(f"  User messages: {user_count}")
        print(f"  Assistant messages: {assistant_count}")
        if tool_count:
            print(f"  Tool calls: {tool_count}")
        
        # Tool call breakdown
        if tool_count:
            tool_names = {}
            for b in bubbles:
                if b['has_tool_call']:
                    name = b['tool_call'].get('name', 'unknown')
                    tool_names[name] = tool_names.get(name, 0) + 1
            
            if tool_names:
                print(f"\n  Tool call breakdown:")
                for name, count in sorted(tool_names.items(), key=lambda x: x[1], reverse=True):
                    print(f"    {name}: {count}")
        
        total_input = sum(b['input_tokens'] for b in bubbles)
        total_output = sum(b['output_tokens'] for b in bubbles)
        
        if total_input or total_output:
            print(f"\n  Total tokens: {total_input + total_output} (Input: {total_input}, Output: {total_output})")
        
        print(f"{'='*80}\n")
    
    return 0


if __name__ == '__main__':
    exit(main())

