"""
Database access and workspace extraction functions.
"""

import sqlite3
import json
import os
from pathlib import Path


STATE_DB = Path.home() / "Library/Application Support/Cursor/User/globalStorage/state.vscdb"


def get_workspace_from_message_request_context(conn, bubble_key):
    """Get workspace path from messageRequestContext table - tries multiple methods"""
    if not bubble_key:
        return None
    
    # Extract conversation_id and bubble_id from the key
    # Key formats: bubbleId:{conversation_id}:{bubble_id} or similar
    parts = bubble_key.split(':')
    if len(parts) < 3:
        return None
    
    conversation_id = parts[1] if len(parts) > 1 else None
    bubble_id = parts[2] if len(parts) > 2 else None
    
    if not conversation_id:
        return None
    
    cursor = conn.cursor()
    
    # Method 1: Try messageRequestContext:{conversation_id}:{bubble_id}
    if bubble_id:
        context_key = f"messageRequestContext:{conversation_id}:{bubble_id}"
        try:
            cursor.execute("SELECT value FROM cursorDiskKV WHERE key = ?", (context_key,))
            result = cursor.fetchone()
            if result and result[0] is not None:  # Check that value is not NULL
                context_data = json.loads(result[0])
                # Check projectLayouts for workspace path
                workspace = _extract_workspace_from_context(context_data)
                if workspace:
                    return workspace
        except (json.JSONDecodeError, TypeError, sqlite3.Error):
            pass
    
    # Method 2: Try messageRequestContext:{conversation_id} (conversation-level)
    if conversation_id:
        context_key = f"messageRequestContext:{conversation_id}"
        try:
            cursor.execute("SELECT value FROM cursorDiskKV WHERE key = ?", (context_key,))
            result = cursor.fetchone()
            if result and result[0] is not None:  # Check that value is not NULL
                context_data = json.loads(result[0])
                workspace = _extract_workspace_from_context(context_data)
                if workspace:
                    return workspace
        except (json.JSONDecodeError, TypeError, sqlite3.Error):
            pass
    
    # Method 3: Search for any messageRequestContext with this conversation_id
    if conversation_id:
        try:
            cursor.execute("SELECT value FROM cursorDiskKV WHERE key LIKE ?", (f"messageRequestContext:{conversation_id}%",))
            results = cursor.fetchall()
            for result in results:
                if result and result[0] is not None:  # Check that value is not NULL
                    try:
                        context_data = json.loads(result[0])
                        workspace = _extract_workspace_from_context(context_data)
                        if workspace:
                            return workspace
                    except (json.JSONDecodeError, TypeError):
                        continue
        except sqlite3.Error:
            pass
    
    return None


def _extract_workspace_from_context(context_data):
    """Extract workspace path from context data - tries multiple locations"""
    if not isinstance(context_data, dict):
        return None
    
    # Check projectLayouts for workspace path
    if context_data.get('projectLayouts'):
        for layout in context_data['projectLayouts']:
            # projectLayouts items might be strings (JSON) or dicts
            if isinstance(layout, str):
                try:
                    layout = json.loads(layout)
                except json.JSONDecodeError:
                    continue
            if isinstance(layout, dict):
                # Check for the absolute path in the directory tree
                list_dir_result = layout.get('listDirV2Result', {})
                if list_dir_result:
                    dir_tree_root = list_dir_result.get('directoryTreeRoot', {})
                    if dir_tree_root and dir_tree_root.get('absPath'):
                        return dir_tree_root['absPath']
    
    # Check for workspace path directly in context
    if context_data.get('workspacePath'):
        return context_data['workspacePath']
    
    if context_data.get('workspace'):
        workspace = context_data['workspace']
        if isinstance(workspace, str):
            return workspace
        if isinstance(workspace, dict) and workspace.get('path'):
            return workspace['path']
    
    # Check for rootPath or similar
    if context_data.get('rootPath'):
        return context_data['rootPath']
    
    return None


def get_workspace_for_bubble(bubble_info, conn):
    """Get workspace path for a bubble, trying multiple methods including fallbacks"""
    if not conn or not bubble_info.get('bubble_key'):
        return None
    
    if os.environ.get('DEBUG'):
        rowid = bubble_info.get('rowid', 'unknown')
        if int(rowid) % 100 == 0 if isinstance(rowid, int) else False:
            print(f"[DEBUG] get_workspace_for_bubble: rowid={rowid}")
    
    bubble_key = bubble_info['bubble_key']
    
    # Method 1: Try messageRequestContext lookup
    cwd = get_workspace_from_message_request_context(conn, bubble_key)
    if cwd:
        return cwd
    
    # Method 2: SKIP file inference for now - it's probably what's hanging
    # cwd = _infer_workspace_from_files(bubble_info, conn, conversation_id)
    # if cwd:
    #     return cwd
    
    return None


def _infer_workspace_from_files(bubble_info, conn, conversation_id):
    """Try to infer workspace from attached files or other bubbles in the same conversation"""
    # First, try to get workspace from attached files
    attached_files = bubble_info.get('attached_files_list', [])
    if attached_files:
        # Get the common directory path from attached files
        file_paths = [Path(f) for f in attached_files if f and Path(f).is_absolute()]
        if file_paths:
            # Find common parent directory
            common_parts = None
            for file_path in file_paths:
                parts = file_path.parts
                if common_parts is None:
                    common_parts = parts
                else:
                    # Find common prefix
                    min_len = min(len(common_parts), len(parts))
                    common_parts = [p for i, p in enumerate(common_parts[:min_len]) if p == parts[i]]
                    if not common_parts:
                        break
            
            if common_parts and len(common_parts) >= 2:
                # Reconstruct path from common parts
                # common_parts[0] is typically '/' for absolute paths
                if common_parts[0] == '/':
                    inferred_path = Path('/' + '/'.join(common_parts[1:]))
                else:
                    inferred_path = Path('/'.join(common_parts))
                if inferred_path.exists() and inferred_path.is_dir():
                    return str(inferred_path)
    
    # Second, try to find workspace from other bubbles in the same conversation
    if conversation_id and conn:
        try:
            cursor = conn.cursor()
            # Look for other bubbles in the same conversation
            cursor.execute("SELECT key, value FROM cursorDiskKV WHERE key LIKE ?", (f"bubbleId:{conversation_id}:%",))
            results = cursor.fetchall()
            for key, value_json in results:
                if not value_json:
                    continue
                try:
                    data = json.loads(value_json)
                    # Try to get workspace from this bubble's context
                    workspace = get_workspace_from_message_request_context(conn, key)
                    if workspace:
                        return workspace
                except (json.JSONDecodeError, TypeError):
                    continue
        except sqlite3.Error:
            pass
    
    return None

