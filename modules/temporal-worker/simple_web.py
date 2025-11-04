#!/usr/bin/env python3
"""
Minimal web interface for compliance testing.
This is a VERY basic interface for the frontend team to see what needs to be built.

Run: python simple_web.py
Then open: http://localhost:8000
"""
from http.server import HTTPServer, BaseHTTPRequestHandler
import json
import asyncio
import urllib.parse
from test_compliance import test_compliance_text, TEMPORAL_HOST
from check_workflow import check_workflow as check_wf_status

PORT = 8000


HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>Supplier Compliance Tester</title>
    <style>
        body {{ font-family: Arial, sans-serif; max-width: 800px; margin: 50px auto; padding: 20px; }}
        h1 {{ color: #333; }}
        textarea {{ width: 100%; height: 200px; padding: 10px; font-size: 14px; }}
        input[type="text"] {{ width: 100%; padding: 10px; font-size: 14px; margin-bottom: 15px; }}
        button {{ background: #007bff; color: white; padding: 12px 30px; border: none;
                 font-size: 16px; cursor: pointer; border-radius: 4px; }}
        button:hover {{ background: #0056b3; }}
        .result {{ margin-top: 30px; padding: 20px; border: 1px solid #ddd; border-radius: 4px; }}
        .result h2 {{ margin-top: 0; }}
        .score {{ font-size: 24px; font-weight: bold; }}
        .flagged {{ color: #dc3545; }}
        .approved {{ color: #28a745; }}
        label {{ font-weight: bold; margin-top: 10px; display: block; }}
    </style>
</head>
<body>
    <h1>🔍 Supplier Compliance Tester</h1>
    <p><em>Minimal interface for testing - Frontend team should style this properly</em></p>

    <form method="POST" action="/submit">
        <label>Supplier ID:</label>
        <input type="text" name="supplier_id" placeholder="e.g., SUP-001" required>

        <label>Compliance Text to Analyze:</label>
        <textarea name="compliance_text" placeholder="Paste supplier information, financial data, labor practices, etc." required></textarea>

        <button type="submit">Analyze Compliance</button>
    </form>

    <hr style="margin: 40px 0;">

    <h2>Check Workflow Status</h2>
    <form method="GET" action="/check">
        <label>Workflow ID:</label>
        <input type="text" name="workflow_id" placeholder="compliance-SUP-001-20250104-123456" required>
        <button type="submit">Check Status</button>
    </form>
</body>
</html>
"""

RESULT_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>Analysis Results</title>
    <style>
        body {{ font-family: Arial, sans-serif; max-width: 800px; margin: 50px auto; padding: 20px; }}
        .result {{ padding: 20px; border: 2px solid #ddd; border-radius: 8px; margin: 20px 0; }}
        .score {{ font-size: 32px; font-weight: bold; margin: 10px 0; }}
        .flagged {{ color: #dc3545; }}
        .approved {{ color: #28a745; }}
        .rationale {{ background: #f8f9fa; padding: 15px; border-radius: 4px; margin: 15px 0; }}
        button {{ background: #007bff; color: white; padding: 12px 30px; border: none;
                 font-size: 16px; cursor: pointer; border-radius: 4px; margin: 10px 5px; }}
        button:hover {{ background: #0056b3; }}
        a {{ text-decoration: none; }}
    </style>
</head>
<body>
    <h1>🤖 AI Compliance Analysis Results</h1>

    <div class="result">
        <h2>Supplier: {supplier_id}</h2>
        <h3>Workflow: {workflow_id}</h3>

        <p><strong>Score:</strong> <span class="score {score_class}">{score}/100</span></p>
        <p><strong>Status:</strong> <span class="{status_class}">{status}</span></p>

        <div class="rationale">
            <strong>AI Rationale:</strong>
            <p>{rationale}</p>
        </div>

        {action_buttons}
    </div>

    <a href="/"><button>← Back to Form</button></a>
</body>
</html>
"""


class ComplianceHandler(BaseHTTPRequestHandler):

    def do_GET(self):
        if self.path == '/':
            self.send_response(200)
            self.send_header('Content-type', 'text/html; charset=utf-8')
            self.end_headers()
            self.wfile.write(HTML_TEMPLATE.encode('utf-8'))

        elif self.path.startswith('/check'):
            # Parse query params
            query = urllib.parse.urlparse(self.path).query
            params = urllib.parse.parse_qs(query)
            workflow_id = params.get('workflow_id', [None])[0]

            if workflow_id:
                # Check workflow status (synchronously for simple server)
                result = self._check_workflow_sync(workflow_id)

                self.send_response(200)
                self.send_header('Content-type', 'text/html; charset=utf-8')
                self.end_headers()
                self.wfile.write(result.encode('utf-8'))
            else:
                self.send_response(400)
                self.end_headers()
                self.wfile.write(b"Missing workflow_id")
        else:
            self.send_response(404)
            self.end_headers()

    def do_POST(self):
        if self.path == '/submit':
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length).decode('utf-8')
            params = urllib.parse.parse_qs(post_data)

            supplier_id = params.get('supplier_id', [''])[0]
            compliance_text = params.get('compliance_text', [''])[0]

            if supplier_id and compliance_text:
                # Run workflow (synchronously for simple server)
                result = self._run_workflow_sync(supplier_id, compliance_text)

                self.send_response(200)
                self.send_header('Content-type', 'text/html; charset=utf-8')
                self.end_headers()
                self.wfile.write(result.encode('utf-8'))
            else:
                self.send_response(400)
                self.end_headers()
                self.wfile.write(b"Missing supplier_id or compliance_text")

        elif self.path == '/approve':
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length).decode('utf-8')
            params = urllib.parse.parse_qs(post_data)

            workflow_id = params.get('workflow_id', [''])[0]

            if workflow_id:
                result = self._approve_workflow_sync(workflow_id)
                self.send_response(200)
                self.send_header('Content-type', 'text/html; charset=utf-8')
                self.end_headers()
                self.wfile.write(result.encode('utf-8'))
            else:
                self.send_response(400)
                self.end_headers()
                self.wfile.write(b"Missing workflow_id")

        else:
            self.send_response(404)
            self.end_headers()

    def _run_workflow_sync(self, supplier_id, compliance_text):
        """Run workflow synchronously and return HTML result."""
        async def run():
            return await test_compliance_text(supplier_id, compliance_text, wait_for_completion=False)

        workflow_id = asyncio.run(run())

        return f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <title>Workflow Started</title>
            <style>
                body {{{{ font-family: Arial; max-width: 800px; margin: 50px auto; padding: 20px; }}}}
                .workflow-id {{{{ background: #f8f9fa; padding: 15px; border-radius: 4px;
                              font-family: monospace; font-size: 14px; margin: 20px 0;
                              border-left: 4px solid #007bff; }}}}
                button {{{{ background: #007bff; color: white; padding: 12px 30px; border: none;
                         font-size: 16px; cursor: pointer; border-radius: 4px; margin: 10px 5px; }}}}
                button:hover {{{{ background: #0056b3; }}}}
                a {{{{ text-decoration: none; }}}}
            </style>
        </head>
        <body>
            <h1>✅ Workflow Started</h1>

            <div class="workflow-id">
                <strong>Workflow ID:</strong><br>
                {workflow_id}
            </div>

            <p>⏳ The AI is analyzing the compliance text. This usually takes 3-5 seconds.</p>
            <p>⚠️ <strong>Save this Workflow ID</strong> - you'll need it to check results!</p>

            <p>
                <a href="/check?workflow_id={workflow_id}">
                    <button>🔍 Check Results Now</button>
                </a>
            </p>

            <p><a href="/"><button>← Back to Form</button></a></p>

            <hr style="margin: 30px 0;">
            <p><em>Wait at least 5 seconds before checking results to allow AI analysis to complete.</em></p>
        </body>
        </html>
        """

    def _check_workflow_sync(self, workflow_id):
        """Check workflow and return HTML result."""
        # Import here to avoid circular imports
        from temporalio.client import Client
        from workflows import SupplierOnboardingWorkflow

        async def check():
            client = await Client.connect(TEMPORAL_HOST)
            handle = client.get_workflow_handle(workflow_id)

            try:
                describe = await handle.describe()
                status = describe.status.name

                if status == "RUNNING":
                    review_status = await handle.query(SupplierOnboardingWorkflow.get_review_status)
                    return {
                        "status": "RUNNING",
                        "review": review_status,
                        "workflow_id": workflow_id
                    }
                elif status == "COMPLETED":
                    result = await handle.result()
                    return {
                        "status": "COMPLETED",
                        "result": result,
                        "workflow_id": workflow_id
                    }
                else:
                    return {"status": status, "workflow_id": workflow_id}
            except Exception as e:
                return {"status": "ERROR", "error": str(e), "workflow_id": workflow_id}

        result = asyncio.run(check())

        # Format HTML response
        if result["status"] == "RUNNING" and "review" in result:
            review = result["review"]
            flagged = review.get("is_flagged", False)

            action_html = ""
            if flagged:
                action_html = f"""
                <p><strong>⚠️ This supplier has been flagged and requires manual approval.</strong></p>
                <form method="POST" action="/approve">
                    <input type="hidden" name="workflow_id" value="{workflow_id}">
                    <button type="submit" style="background: #28a745;">✅ Approve Supplier</button>
                </form>
                """
            else:
                action_html = "<p>✅ No issues detected. Workflow completing automatically...</p>"

            return RESULT_TEMPLATE.format(
                supplier_id=review.get("supplier_id", "N/A"),
                workflow_id=workflow_id,
                score=review.get("score", "N/A"),
                score_class="flagged" if flagged else "approved",
                status="🚩 FLAGGED - Requires Approval" if flagged else "✅ APPROVED",
                status_class="flagged" if flagged else "approved",
                rationale=review.get("rationale", "N/A"),
                action_buttons=action_html
            )
        elif result["status"] == "COMPLETED":
            final_result = result.get("result", {})
            return RESULT_TEMPLATE.format(
                supplier_id=final_result.get("supplier_id", "N/A"),
                workflow_id=workflow_id,
                score="N/A",
                score_class="approved",
                status=f"✅ COMPLETED - {final_result.get('status', 'N/A')}",
                status_class="approved",
                rationale="Workflow completed successfully.",
                action_buttons=""
            )
        else:
            error_msg = f"<p><strong>Error:</strong> {result.get('error')}</p>" if 'error' in result else ""
            return f"""
            <!DOCTYPE html>
            <html>
            <head><meta charset="UTF-8"><title>Workflow Status</title></head>
            <body style="font-family: Arial; max-width: 800px; margin: 50px auto; padding: 20px;">
            <h1>Workflow Status</h1>
            <p><strong>Status:</strong> {result.get('status', 'UNKNOWN')}</p>
            <p><strong>Workflow ID:</strong> {workflow_id}</p>
            {error_msg}
            <a href="/"><button>← Back</button></a>
            </body></html>
            """

    def _approve_workflow_sync(self, workflow_id):
        """Send approval signal and wait for completion."""
        from temporalio.client import Client
        from workflows import SupplierOnboardingWorkflow

        async def approve():
            client = await Client.connect(TEMPORAL_HOST)
            handle = client.get_workflow_handle(workflow_id)

            try:
                # Send approval signal
                await handle.signal(SupplierOnboardingWorkflow.manual_approval_signal)

                # Wait for completion
                result = await handle.result()

                return {"status": "COMPLETED", "result": result}
            except Exception as e:
                return {"status": "ERROR", "error": str(e)}

        result = asyncio.run(approve())

        if result["status"] == "COMPLETED":
            final_result = result.get("result", {})
            return f"""
            <!DOCTYPE html>
            <html>
            <head>
                <meta charset="UTF-8">
                <title>Approved</title>
                <style>
                    body {{{{ font-family: Arial; max-width: 800px; margin: 50px auto; padding: 20px; }}}}
                    .success {{{{ background: #d4edda; border: 1px solid #c3e6cb; color: #155724;
                              padding: 20px; border-radius: 4px; margin: 20px 0; }}}}
                    button {{{{ background: #007bff; color: white; padding: 12px 30px; border: none;
                             font-size: 16px; cursor: pointer; border-radius: 4px; }}}}
                    a {{{{ text-decoration: none; }}}}
                </style>
            </head>
            <body>
                <h1>✅ Supplier Approved!</h1>

                <div class="success">
                    <h2>Workflow Completed Successfully</h2>
                    <p><strong>Supplier ID:</strong> {final_result.get('supplier_id', 'N/A')}</p>
                    <p><strong>Final Status:</strong> {final_result.get('status', 'N/A')}</p>
                    <p><strong>Workflow ID:</strong> {workflow_id}</p>
                </div>

                <p>The supplier has been approved and the onboarding process is complete.</p>

                <a href="/"><button>← Back to Home</button></a>
            </body>
            </html>
            """
        else:
            return f"""
            <!DOCTYPE html>
            <html>
            <head>
                <meta charset="UTF-8">
                <title>Error</title>
            </head>
            <body style="font-family: Arial; max-width: 800px; margin: 50px auto; padding: 20px;">
                <h1>❌ Error</h1>
                <p><strong>Could not approve workflow:</strong> {result.get('error', 'Unknown error')}</p>
                <p><strong>Workflow ID:</strong> {workflow_id}</p>
                <a href="/"><button>← Back</button></a>
            </body>
            </html>
            """

    def log_message(self, format, *args):
        # Suppress default logging
        pass


def run_server():
    # Bind to 0.0.0.0 to allow access from Windows (WSL2)
    server = HTTPServer(('0.0.0.0', PORT), ComplianceHandler)

    # Get WSL2 IP for Windows access
    import socket
    hostname = socket.gethostname()
    wsl_ip = socket.gethostbyname(hostname)

    print(f"\n{'='*60}")
    print(f"🌐 Minimal Web Interface Running")
    print(f"{'='*60}")
    print(f"\n   From WSL2:     http://localhost:{PORT}")
    print(f"   From Windows:  http://{wsl_ip}:{PORT}")
    print(f"\n   Press Ctrl+C to stop\n")

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n\n👋 Server stopped")
        server.shutdown()


if __name__ == "__main__":
    run_server()
