import base64
import io
import os
import shutil
import subprocess
import tempfile
import urllib.request

from mcp.server.fastmcp import FastMCP
from pydantic import BaseModel, Field, ConfigDict

mcp = FastMCP("roebling_mcp")

GOOGLE_DOC_ID = "1Itl-a5Htq6eZOtmTUVbvtzUmGKMpRl-gMca7VJ-yg0w"
EXPORT_URL = f"https://docs.google.com/document/d/{GOOGLE_DOC_ID}/export?format=docx"


class GenerateProposalInput(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, validate_assignment=True, extra="forbid")

    customer_name: str = Field(
        ...,
        description="Name of the customer, e.g. 'PROOF' or 'Ginkgo Bioworks'",
        min_length=1,
        max_length=200,
    )
    eap_price: str = Field(
        ...,
        description="EAP discounted subscription price shown to customer, e.g. '$28,000'",
        min_length=1,
        max_length=50,
    )
    standard_price: str = Field(
        ...,
        description="Standard list price shown as strikethrough, e.g. '$36,000'",
        min_length=1,
        max_length=50,
    )


def normalize_price(price: str) -> str:
    """Normalize price to $XX,XXX format."""
    price = price.strip()
    if not price.startswith("$"):
        # Remove any existing commas, parse as int, reformat
        digits = price.replace(",", "").replace("$", "")
        try:
            price = f"${int(digits):,}"
        except ValueError:
            pass
    return price


@mcp.tool(
    name="generate_proposal",
    annotations={
        "title": "Generate Roebling Proposal",
        "readOnlyHint": False,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": True,
    },
)
async def generate_proposal(params: GenerateProposalInput) -> str:
    """Generate a formatted Roebling proposal .docx by fetching the latest template
    from Google Drive and substituting customer name and pricing.

    Args:
        params (GenerateProposalInput): Validated input containing:
            - customer_name (str): Name of the customer
            - eap_price (str): EAP discounted price, e.g. '$28,000'
            - standard_price (str): Standard list price, e.g. '$36,000'

    Returns:
        str: JSON with base64-encoded .docx file and filename, or error message.
    """
    import json

    customer_name = params.customer_name
    eap_price = normalize_price(params.eap_price)
    standard_price = normalize_price(params.standard_price)

    with tempfile.TemporaryDirectory() as tmpdir:
        template_path = os.path.join(tmpdir, "roebling_template.docx")
        unpacked_path = os.path.join(tmpdir, "unpacked")
        output_path = os.path.join(tmpdir, "output.docx")

        # 1. Download latest template from Google Drive
        try:
            urllib.request.urlretrieve(EXPORT_URL, template_path)
        except Exception as e:
            return json.dumps({"error": f"Failed to download template from Google Drive: {e}"})

        if not os.path.exists(template_path) or os.path.getsize(template_path) < 5000:
            return json.dumps({"error": "Downloaded template is too small — check Google Doc permissions (must be 'Anyone with the link can view')"})

        # 2. Unpack
        result = subprocess.run(
            ["python", "./scripts/office/unpack.py", template_path, unpacked_path],
            capture_output=True, text=True
        )
        if result.returncode != 0:
            return json.dumps({"error": f"Failed to unpack template: {result.stderr}"})

        # 3. Replace placeholders
        doc_xml_path = os.path.join(unpacked_path, "word", "document.xml")
        with open(doc_xml_path) as f:
            xml = f.read()

        xml = xml.replace("[Customer]", customer_name)
        xml = xml.replace("[$36,000]", standard_price)
        xml = xml.replace("[$28,000]", eap_price)

        with open(doc_xml_path, "w") as f:
            f.write(xml)

        # 4. Repack
        result = subprocess.run(
            ["python", "./scripts/office/pack.py",
             unpacked_path, output_path, "--original", template_path],
            capture_output=True, text=True
        )
        if result.returncode != 0:
            return json.dumps({"error": f"Failed to repack document: {result.stderr}"})

        # 5. Return as base64
        with open(output_path, "rb") as f:
            docx_b64 = base64.b64encode(f.read()).decode("ascii")

        safe_name = customer_name.replace(" ", "_").replace("/", "-")
        filename = f"Roebling_Proposal_{safe_name}.docx"

        return json.dumps({
            "success": True,
            "filename": filename,
            "docx_base64": docx_b64,
            "message": f"Proposal for {customer_name} generated successfully."
        })


if __name__ == "__main__":
    mcp.run(transport="streamable-http", port=int(os.environ.get("PORT", 8000)))
