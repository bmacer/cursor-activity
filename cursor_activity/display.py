"""
Display and output formatting functions for bubbles and tool calls.
"""

from pathlib import Path
from .utils import Colors
from .db import get_workspace_for_bubble


def display_bubble(info, verbose=False, show_tools=True, user_messages_only=False, user_and_responses_only=False, extremely_verbose=False, conn=None):
    """Display bubble information in a readable format"""
    msg_type_map = {1: "USER", 2: "ASSISTANT", None: "UNKNOWN"}
    msg_type = msg_type_map.get(info['type'], f"TYPE_{info['type']}")
    
    is_empty = not info['text'] and not info['thinking'] and info['input_tokens'] == 0
    
    # Special mode: user messages only without verbose - just show the text
    if user_messages_only and info['type'] == 1 and not verbose and not extremely_verbose:
        # Get workspace from messageRequestContext (skip last_terminal_cwd)
        cwd = get_workspace_for_bubble(info, conn)
        
        if cwd:
            # Show shortened path for readability
            cwd_path = Path(cwd)
            short_cwd = '/'.join(cwd_path.parts[-3:]) if len(cwd_path.parts) > 3 else cwd
            print(f"📂 ~/{short_cwd}\n")
        
        print(info['text'])
        print(f"\n{'='*80}\n")
        return
    
    # Special mode: user messages and responses - clean format
    if user_and_responses_only and not verbose and not extremely_verbose:
        if info['type'] == 1:
            # Get workspace from messageRequestContext (skip last_terminal_cwd)
            cwd = get_workspace_for_bubble(info, conn)
            
            if cwd:
                cwd_path = Path(cwd)
                short_cwd = '/'.join(cwd_path.parts[-3:]) if len(cwd_path.parts) > 3 else cwd
                print(f"📂 ~/{short_cwd}")
            
            print(f"USER: {info['text']}")
        elif info['type'] == 2 and info['text']:
            print(f"ASSISTANT: {info['text']}")
        if info['text']:  # Only print separator if there was actual text
            print(f"\n{'='*80}\n")
        return
    
    print(f"\n{'='*80}")
    
    # Show ROWID, Bubble ID, Capability Type only in extremely-verbose mode
    if extremely_verbose:
        print(f"ROWID: {info['rowid']} | Bubble ID: {info['bubble_id'][:16]}...")
        print(f"Type: {msg_type} | Created: {info['created_at']}")
        if info['capability_type']:
            print(f"Capability Type: {info['capability_type']}")
    else:
        print(f"Type: {msg_type} | Created: {info['created_at']}")
    
    if is_empty and not verbose:
        print("  [Empty/Placeholder bubble - use --verbose to see details]")
        return
    
    if info['type'] == 1:  # User message
        print(f"\n📝 USER PROMPT:")
        
        # Get workspace from messageRequestContext (skip last_terminal_cwd)
        cwd = get_workspace_for_bubble(info, conn)
        
        if cwd:
            # Show full path in verbose/extremely-verbose, shortened otherwise
            if verbose or extremely_verbose:
                print(f"  📂 Working Directory: {cwd}")
            else:
                # Show just the last 2-3 path components for readability
                cwd_path = Path(cwd)
                short_cwd = '/'.join(cwd_path.parts[-3:]) if len(cwd_path.parts) > 3 else cwd
                print(f"  📂 Working Directory: ~/{short_cwd}")
        
        # Show full text in extremely-verbose, truncated otherwise
        if extremely_verbose or len(info['text']) <= 200:
            print(f"  {info['text']}")
        else:
            print(f"  {info['text'][:200]}...")
        
        if extremely_verbose:
            print(f"\n  Agentic: {info['is_agentic']}")
            if info.get('model_name') and info['model_name'] != 'unknown':
                print(f"  Model: {info['model_name']}")
            if info.get('unified_mode'):
                print(f"  Unified Mode: {info['unified_mode']}")
            if info.get('request_id'):
                print(f"  Request ID: {info['request_id']}")
    
    elif info['type'] == 2:  # Assistant message
        if info['thinking']:
            print(f"\n💭 THINKING:")
            # Show full thinking in extremely-verbose
            if extremely_verbose or len(info['thinking']) <= 200:
                print(f"  {info['thinking']}")
            else:
                print(f"  {info['thinking'][:200]}...")
        
        if info['text']:
            print(f"\n🤖 RESPONSE:")
            # Show full response in extremely-verbose
            if extremely_verbose or len(info['text']) <= 200:
                print(f"  {info['text']}")
            else:
                print(f"  {info['text'][:200]}...")
    
    # Tool call display
    if show_tools and info['has_tool_call']:
        display_tool_call_inline(info['tool_call'], verbose)
    
    # Token information
    if info['input_tokens'] or info['output_tokens']:
        print(f"\n📊 TOKENS:")
        print(f"  Input: {info['input_tokens']} | Output: {info['output_tokens']} | Total: {info['input_tokens'] + info['output_tokens']}")
    
    # Context information - only in extremely-verbose mode
    if extremely_verbose:
        context_items = []
        if info['attached_code_chunks']:
            context_items.append(f"Code Chunks: {info['attached_code_chunks']}")
        if info['codebase_context_chunks']:
            context_items.append(f"Codebase Context: {info['codebase_context_chunks']}")
        if info['recently_viewed_files']:
            context_items.append(f"Recent Files: {info['recently_viewed_files']}")
        if info['tool_results']:
            context_items.append(f"Tool Results: {info['tool_results']}")
        if info['code_blocks']:
            context_items.append(f"Code Blocks: {info['code_blocks']}")
        
        if context_items:
            print(f"\n📚 CONTEXT:")
            print(f"  {' | '.join(context_items)}")
        
        # Show list of viewed files
        if info['viewed_files_list']:
            print(f"\n  Recently Viewed Files:")
            for f in info['viewed_files_list']:
                print(f"    - {f}")
        
        # Show list of attached files
        if info['attached_files_list']:
            print(f"\n  Attached Files:")
            for f in info['attached_files_list']:
                print(f"    - {f}")
    
    # Verbose mode - show more details
    if verbose:
        # Metadata
        meta_items = []
        if info.get('model_name') and info['model_name'] != 'unknown':
            meta_items.append(f"Model: {info['model_name']}")
        if info.get('unified_mode'):
            meta_items.append(f"Unified Mode: {info['unified_mode']}")
        if info.get('is_refunded'):
            meta_items.append(f"Refunded: {info['is_refunded']}")
        if info.get('is_quick_search'):
            meta_items.append(f"Quick Search: {info['is_quick_search']}")
        if info.get('thinking_duration_ms'):
            meta_items.append(f"Thinking Duration: {info['thinking_duration_ms']}ms")
        
        # Only show metadata section in extremely-verbose mode
        if meta_items and extremely_verbose:
            print(f"\n🔍 METADATA:")
            print(f"  {' | '.join(meta_items)}")
        
        # Timing information
        if info.get('timing_total_ms', 0) > 0:
            print(f"\n⏱️  TIMING:")
            print(f"  Total Duration: {info['timing_total_ms']}ms")
        
        # Extended context information
        extended_context = []
        if info.get('lint_errors'):
            extended_context.append(f"Lints: {info['lint_errors']}")
        if info.get('approximate_lint_errors'):
            extended_context.append(f"Approx Lint Errors: {info['approximate_lint_errors']}")
        if info.get('git_diffs'):
            extended_context.append(f"Git Diffs: {info['git_diffs']}")
        if info.get('commits'):
            extended_context.append(f"Commits: {info['commits']}")
        if info.get('pull_requests'):
            extended_context.append(f"Pull Requests: {info['pull_requests']}")
        if info.get('interpreter_results'):
            extended_context.append(f"Interpreter Results: {info['interpreter_results']}")
        if info.get('assistant_suggested_diffs'):
            extended_context.append(f"Suggested Diffs: {info['assistant_suggested_diffs']}")
        if info.get('suggested_code_blocks'):
            extended_context.append(f"Suggested Code Blocks: {info['suggested_code_blocks']}")
        if info.get('notepads'):
            extended_context.append(f"Notepads: {info['notepads']}")
        if info.get('todos'):
            extended_context.append(f"Todos: {info['todos']}")
        if info.get('console_logs'):
            extended_context.append(f"Console Logs: {info['console_logs']}")
        if info.get('mcp_descriptors'):
            extended_context.append(f"MCP Descriptors: {info['mcp_descriptors']}")
        if info.get('capabilities'):
            extended_context.append(f"Capabilities: {info['capabilities']}")
        if info.get('context_pieces'):
            extended_context.append(f"Context Pieces: {info['context_pieces']}")
        if info.get('attached_folders'):
            extended_context.append(f"Attached Folders: {info['attached_folders']}")
        if info.get('images'):
            extended_context.append(f"Images: {info['images']}")
        if info.get('human_changes'):
            extended_context.append(f"Human Changes: {info['human_changes']}")
        if info.get('deleted_files'):
            extended_context.append(f"Deleted Files: {info['deleted_files']}")
        if info.get('ai_web_search_results'):
            extended_context.append(f"AI Web Search: {info['ai_web_search_results']}")
        if info.get('external_links'):
            extended_context.append(f"External Links: {info['external_links']}")
        if info.get('knowledge_items'):
            extended_context.append(f"Knowledge Items: {info['knowledge_items']}")
        
        if extended_context:
            print(f"\n📊 EXTENDED CONTEXT:")
            print(f"  {' | '.join(extended_context)}")
        
        # IDs
        if extremely_verbose and (info.get('request_id') or info.get('usage_uuid') or info.get('server_bubble_id')):
            print(f"\n🆔 IDENTIFIERS:")
            if info.get('request_id'):
                print(f"  Request ID: {info['request_id']}")
            if info.get('usage_uuid'):
                print(f"  Usage UUID: {info['usage_uuid']}")
            if info.get('server_bubble_id'):
                print(f"  Server Bubble ID: {info['server_bubble_id']}")
        
        if info['viewed_files_list']:
            print(f"\n  Recently Viewed Files:")
            for f in info['viewed_files_list']:
                print(f"    - {f}")
        
        if info['attached_files_list']:
            print(f"\n  Attached Files:")
            for f in info['attached_files_list']:
                print(f"    - {f}")


def display_tool_call_inline(tool, verbose=False):
    """Display a tool call inline within a bubble"""
    print(f"\n⚡ {Colors.YELLOW}TOOL CALL:{Colors.RESET} {Colors.CYAN}{tool['name']}{Colors.RESET} | Status: {tool['status']}")
    
    if tool['command']:
        print(f"  Command: {tool['command'][:100]}..." if len(tool['command']) > 100 else f"  Command: {tool['command']}")
    
    if tool.get('file_path'):
        print(f"  File: {tool['file_path']}")
    
    if tool['output']:
        output = tool['output']
        if not verbose and len(output) > 200:
            print(f"  Output: {output[:200]}...")
        else:
            lines = output.split('\n')
            if len(lines) > 5 and not verbose:
                print(f"  Output: {chr(10).join(lines[:5])}... ({len(lines)} lines total)")
            else:
                print(f"  Output: {output}")
    
    if tool['exit_code'] != '':
        status_color = Colors.GREEN if tool['exit_code'] == 0 else Colors.RED
        print(f"  {status_color}Exit Code: {tool['exit_code']}{Colors.RESET}")


def display_tool_call_full(tool, verbose=False):
    """Display a tool call as a standalone entry"""
    print(f"\n{'='*80}")
    print(f"Tool: {Colors.CYAN}{tool['name']}{Colors.RESET} | Status: {tool['status']}")
    
    if tool['command']:
        print(f"\n⚡ {Colors.YELLOW}COMMAND:{Colors.RESET}")
        print(f"  {tool['command']}")
    
    if tool.get('file_path'):
        print(f"\n📄 {Colors.DIM}File:{Colors.RESET} {tool['file_path']}")
    
    if tool['working_dir']:
        print(f"\n📂 {Colors.DIM}Working Directory:{Colors.RESET} {tool['working_dir']}")
    
    if tool['output']:
        print(f"\n📤 {Colors.GREEN}OUTPUT:{Colors.RESET}")
        output = tool['output']
        if not verbose and len(output) > 500:
            print(f"  {output[:500]}...")
            print(f"{Colors.DIM}  (truncated, use --verbose for full output){Colors.RESET}")
        else:
            print(f"  {output}")
    
    if tool['exit_code'] != '':
        status_color = Colors.GREEN if tool['exit_code'] == 0 else Colors.RED
        print(f"\n{status_color}Exit Code: {tool['exit_code']}{Colors.RESET}")
    
    if tool['rejected']:
        print(f"\n{Colors.RED}⚠️  REJECTED{Colors.RESET}")
    
    if verbose and tool['raw_args']:
        print(f"\n{Colors.DIM}Raw Args:{Colors.RESET}")
        print(f"  {tool['raw_args']}")

