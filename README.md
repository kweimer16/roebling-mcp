# Roebling Proposal MCP Server

MCP server that generates Roebling proposal .docx files from the latest Google Doc template.

## Deploy to Render (free)

1. Push this folder to a GitHub repo
2. Go to render.com → New → Web Service → connect your repo
3. Render auto-detects the config from render.yaml
4. Copy the deployed URL (e.g. https://roebling-mcp.onrender.com)

## Add as Claude Integration

1. Go to Claude Settings → Integrations → Add Integration
2. Enter your Render URL + `/mcp`
3. Done — colleagues just connect it once

## Usage

Ask Claude: "Generate a proposal for [Customer]"
Claude will ask for customer name, EAP price, and standard price, then produce the .docx.
