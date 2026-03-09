---
name: roebling-proposal-generator
description: "Use this skill whenever a user asks to generate a Roebling proposal or partnership proposal document. Triggers: generate a proposal, create a proposal, make a proposal for [customer], new proposal. Prompts for customer name and pricing, then generates a formatted Roebling proposal Word document."
---

# Roebling Proposal Generator

## Step 1: Collect Inputs

Ask each question **separately** and wait for the user's answer before asking the next:

1. "What is the **customer name**?" (e.g. "PROOF", "Ginkgo Bioworks")
2. "What is the **EAP price** — the discounted price the customer will pay?" (e.g. "$28,000")
3. "What is the **standard list price** — the full price that will appear as strikethrough?" (e.g. "$36,000")

## Step 2: Call the MCP Tool

Use the `generate_proposal` tool from the Roebling MCP integration with:
- `customer_name`: the customer name
- `eap_price`: the EAP price
- `standard_price`: the standard list price

## Step 3: Save and Present

The tool returns a base64-encoded .docx. Write it to disk and present it:

```python
import base64, shutil

result_json = <TOOL_RESPONSE>  # parse the JSON returned by the tool
import json
result = json.loads(result_json)

final_path = f"/mnt/user-data/outputs/{result['filename']}"
with open(final_path, "wb") as f:
    f.write(base64.b64decode(result["docx_base64"]))
print(f"Saved: {final_path}")
```

Then call `present_files` with the output path.

## Notes
- Normalize prices to `$XX,XXX` format if needed
- The template is always pulled fresh from Google Drive — design and language changes are automatic
