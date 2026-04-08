from flask import Flask, request, render_template
import sqlite3
from datetime import datetime
import os

app = Flask(__name__)
DATABASE = 'verification.db'

def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

@app.route("/")
def home():
    return render_template(
        "result.html",
        title="Stanford Interlining QR Verification",
        status="info",
        heading="Stanford Interlining QR Verification",
        message="Scan a Stanford QR code or open a verification link containing the code.",
        code=None,
        scan_count=None
    )

@app.route("/verify")
def verify():
    code = request.args.get("code", "").strip()
    
    if not code:
        return render_template(
            "result.html",
            title="No Code Provided",
            status="warning",
            heading="No code provided",
            message="Please scan a valid Stanford QR code.",
            code=None,
            scan_count=None
        )
    
    conn = get_db()
    cursor = conn.cursor()
    
    # Check if code exists
    cursor.execute("SELECT * FROM serials WHERE serial_no = ?", (code,))
    row = cursor.fetchone()
    
    if not row:
        conn.close()
        return render_template(
            "result.html",
            title="Code Not Verified",
            status="danger",
            heading="Code not verified",
            message="Please confirm with Stanford Head Office regarding validity of this roll.",
            code=code,
            scan_count=None
        )
    
    # Check if active
    if row['is_active'].lower() in ['0', 'false', 'no']:
        conn.close()
        return render_template(
            "result.html",
            title="Code Inactive",
            status="danger",
            heading="Code inactive",
            message="Please confirm with Stanford Head Office regarding validity of this roll.",
            code=code,
            scan_count=row['scan_count']
        )
    
    # Update scan counts
    current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    new_scan_count = row['scan_count'] + 1
    
    # Set first scan if null
    if row['first_scan_at'] is None:
        cursor.execute("UPDATE serials SET first_scan_at = ? WHERE serial_no = ?", 
                      (current_time, code))
    
    # Update last scan and count
    cursor.execute("""
        UPDATE serials 
        SET scan_count = ?, last_scan_at = ? 
        WHERE serial_no = ?
    """, (new_scan_count, current_time, code))
    
    conn.commit()
    conn.close()
    
    if new_scan_count <= 3:
        return render_template(
            "result.html",
            title="Official Stanford Interlining Roll",
            status="success",
            heading="Official Stanford Interlining Roll",
            message="This code has been verified successfully.",
            code=code,
            scan_count=new_scan_count
        )
    else:
        return render_template(
            "result.html",
            title="Repeated Scan Warning",
            status="warning",
            heading="Warning",
            message="This code is valid, but it has been scanned multiple times. Please confirm with Stanford Head Office regarding validity of this roll.",
            code=code,
            scan_count=new_scan_count
        )

if __name__ == "__main__":
    # This is for local testing
    app.run(debug=True, host="0.0.0.0", port=5000)
else:
    # This is for Render production
    application = app