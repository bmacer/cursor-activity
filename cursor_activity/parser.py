"""
Parsing functions for bubble messages and tool call data.
"""

import json
from .utils import format_timestamp


def parse_bubble(rowid, key, value_json):
    """Parse a bubble entry (conversation message)"""
    if not value_json:
        return None
    try:
        data = json.loads(value_json)
    except json.JSONDecodeError:
        return None
    
    bubble_info = {
        'rowid': rowid,
        'bubble_id': key.split(':')[-1] if ':' in key else key,
        'bubble_key': key,  # Store the full key for workspace lookup
        'type': data.get('type'),
        'text': (data.get('text') or '').strip(),
        'thinking': (data.get('thinking', {}) or {}).get('text', '').strip() if isinstance(data.get('thinking'), dict) else '',
        'thinking_duration_ms': data.get('thinkingDurationMs', 0),
        'created_at': format_timestamp(data.get('createdAt')),
        'is_agentic': data.get('isAgentic', False),
        'capability_type': data.get('capabilityType'),
        'request_id': data.get('requestId', ''),
        'usage_uuid': data.get('usageUuid', ''),
        'server_bubble_id': data.get('serverBubbleId', ''),
        'model_name': data.get('modelInfo', {}).get('modelName', 'unknown') if data.get('modelInfo') else 'unknown',
        'unified_mode': data.get('unifiedMode'),
        'is_refunded': data.get('isRefunded', False),
        'is_quick_search': data.get('isQuickSearchQuery', False),
        'last_terminal_cwd': data.get('lastTerminalCwd', ''),
    }
    
    # Token counts
    token_count = data.get('tokenCount', {})
    if token_count:
        bubble_info['input_tokens'] = token_count.get('inputTokens', 0)
        bubble_info['output_tokens'] = token_count.get('outputTokens', 0)
    else:
        bubble_info['input_tokens'] = 0
        bubble_info['output_tokens'] = 0
    
    # Context information
    bubble_info['attached_code_chunks'] = len(data.get('attachedCodeChunks', []))
    bubble_info['codebase_context_chunks'] = len(data.get('codebaseContextChunks', []))
    bubble_info['recently_viewed_files'] = len(data.get('recentlyViewedFiles', []))
    bubble_info['tool_results'] = len(data.get('toolResults', []))
    bubble_info['code_blocks'] = len(data.get('codeBlocks', []))
    bubble_info['lint_errors'] = len(data.get('lints', []))
    bubble_info['approximate_lint_errors'] = len(data.get('approximateLintErrors', []))
    bubble_info['git_diffs'] = len(data.get('gitDiffs', []))
    bubble_info['commits'] = len(data.get('commits', []))
    bubble_info['pull_requests'] = len(data.get('pullRequests', []))
    bubble_info['interpreter_results'] = len(data.get('interpreterResults', []))
    bubble_info['assistant_suggested_diffs'] = len(data.get('assistantSuggestedDiffs', []))
    bubble_info['suggested_code_blocks'] = len(data.get('suggestedCodeBlocks', []))
    bubble_info['notepads'] = len(data.get('notepads', []))
    bubble_info['todos'] = len(data.get('todos', []))
    bubble_info['console_logs'] = len(data.get('consoleLogs', []))
    bubble_info['mcp_descriptors'] = len(data.get('mcpDescriptors', []))
    bubble_info['capabilities'] = len(data.get('capabilities', []))
    bubble_info['context_pieces'] = len(data.get('contextPieces', []))
    bubble_info['attached_folders'] = len(data.get('attachedFolders', []))
    bubble_info['images'] = len(data.get('images', []))
    bubble_info['human_changes'] = len(data.get('humanChanges', []))
    bubble_info['deleted_files'] = len(data.get('deletedFiles', []))
    
    # Web and docs
    bubble_info['use_web'] = data.get('useWeb', False)
    bubble_info['web_references'] = len(data.get('webReferences', []))
    bubble_info['docs_references'] = len(data.get('docsReferences', []))
    bubble_info['ai_web_search_results'] = len(data.get('aiWebSearchResults', []))
    bubble_info['external_links'] = len(data.get('externalLinks', []))
    bubble_info['knowledge_items'] = len(data.get('knowledgeItems', []))
    
    # Timing information
    timing = data.get('timingInfo', {})
    if timing:
        bubble_info['timing_client_start'] = timing.get('clientStartTime', 0)
        bubble_info['timing_rpc_send'] = timing.get('clientRpcSendTime', 0)
        bubble_info['timing_settle'] = timing.get('clientSettleTime', 0)
        bubble_info['timing_end'] = timing.get('clientEndTime', 0)
        if timing.get('clientEndTime') and timing.get('clientStartTime'):
            bubble_info['timing_total_ms'] = int(timing.get('clientEndTime', 0) - timing.get('clientStartTime', 0))
        else:
            bubble_info['timing_total_ms'] = 0
    else:
        bubble_info['timing_client_start'] = 0
        bubble_info['timing_rpc_send'] = 0
        bubble_info['timing_settle'] = 0
        bubble_info['timing_end'] = 0
        bubble_info['timing_total_ms'] = 0
    
    # Lists of files/context
    if data.get('recentlyViewedFiles'):
        bubble_info['viewed_files_list'] = [f.get('path', f.get('name', '')) for f in data.get('recentlyViewedFiles', [])][:5]
    else:
        bubble_info['viewed_files_list'] = []
    
    if data.get('attachedCodeChunks'):
        bubble_info['attached_files_list'] = [c.get('path', '') for c in data.get('attachedCodeChunks', []) if c.get('path')][:5]
    else:
        bubble_info['attached_files_list'] = []
    
    # Tool call data from toolFormerData
    tool_former_data = data.get('toolFormerData', {})
    if tool_former_data:
        tool_call = parse_tool_former_data(tool_former_data)
        if tool_call:  # Only set has_tool_call if we got valid data
            bubble_info['has_tool_call'] = True
            bubble_info['tool_call'] = tool_call
        else:
            bubble_info['has_tool_call'] = False
            bubble_info['tool_call'] = None
    else:
        bubble_info['has_tool_call'] = False
        bubble_info['tool_call'] = None
    
    return bubble_info


def parse_tool_former_data(tool_former_data):
    """Parse toolFormerData into a structured format"""
    # Check if this is just an error placeholder with no actual tool data
    if not tool_former_data.get('name') and not tool_former_data.get('toolCallId'):
        # Just an error marker, return None to skip it
        additional_data = tool_former_data.get('additionalData', {})
        if additional_data.get('status') == 'error' and len(tool_former_data) <= 2:
            return None
    
    tool = {
        'tool_id': tool_former_data.get('tool'),
        'tool_call_id': tool_former_data.get('toolCallId', ''),
        'name': tool_former_data.get('name', '') or 'unknown',
        'status': tool_former_data.get('status', ''),
        'raw_args': tool_former_data.get('rawArgs', ''),
        'params': tool_former_data.get('params', ''),
        'result': tool_former_data.get('result', ''),
        'command': '',
        'output': '',
        'exit_code': '',
        'rejected': False,
        'working_dir': '',
    }
    
    # Parse result
    if tool['result']:
        try:
            result_data = json.loads(tool['result'])
            tool['output'] = result_data.get('output', '')
            tool['exit_code'] = result_data.get('exitCodeV2', result_data.get('exitCode', ''))
            tool['rejected'] = result_data.get('rejected', False)
            tool['working_dir'] = result_data.get('resultingWorkingDirectory', '')
        except (json.JSONDecodeError, TypeError):
            pass
    
    # Parse command from raw_args or params
    if tool['raw_args']:
        try:
            args_data = json.loads(tool['raw_args'])
            tool['command'] = args_data.get('command', '')
            tool['file_path'] = args_data.get('file_path', '')
            tool['old_string'] = args_data.get('old_string', '')
            tool['new_string'] = args_data.get('new_string', '')
        except (json.JSONDecodeError, TypeError):
            pass
    
    if not tool['command'] and tool['params']:
        try:
            params_data = json.loads(tool['params'])
            tool['command'] = params_data.get('command', '')
        except (json.JSONDecodeError, TypeError):
            pass
    
    return tool

