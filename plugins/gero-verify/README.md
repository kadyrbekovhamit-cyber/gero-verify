# GERO Verify plugin

Connects the GERO Verify MCP server (`https://www.gero.uz/api/mcp`) and adds a skill that says when to use it.

Tools: `verify_invoice`, `verify_usage`, `verify_duplicates`, `verify_loan_payment`, `verify_loan_apr`, `search_known_errors`, `get_known_error`. All are read-only and need no account or API key.

Install in Claude Code:

    /plugin marketplace add kadyrbekovhamit-cyber/gero-verify
    /plugin install gero-verify@gero

Install in Codex:

    codex plugin marketplace add kadyrbekovhamit-cyber/gero-verify
    codex plugin add gero-verify@gero

Privacy: https://www.gero.uz/verify/privacy/
