import pytest
from pytest_html import extras
import os
from datetime import datetime

# Global counters and test results storage
test_stats = {"passed": 0, "failed": 0, "skipped": 0}
total_duration = 0.0
start_time = None
test_results = []  # Store all test results for custom table

# Load custom CSS
def load_custom_css():
    css_path = os.path.join(os.path.dirname(__file__), 'report_styles.css')
    if os.path.exists(css_path):
        with open(css_path, 'r') as f:
            return f.read()
    return ""

# Per-test screenshot hook
@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    global total_duration
    outcome = yield
    rep = outcome.get_result()

    if rep.when != "call":
        return

    # Update counters and duration
    if rep.passed:
        test_stats["passed"] += 1
    elif rep.failed:
        test_stats["failed"] += 1
    elif rep.skipped:
        test_stats["skipped"] += 1
    total_duration += getattr(rep, 'duration', 0.0)

    # Capture test data for custom table
    test_instance = getattr(item, "instance", None)
    
    # Extract parameters from the test
    test_params = {}
    if hasattr(item, 'callspec'):
        test_params = item.callspec.params
    
    # Get screenshot path
    screenshot_path = None
    if test_instance and hasattr(test_instance, "_last_screenshot"):
        status = "pass" if rep.passed else "fail"
        screenshot_path = test_instance._last_screenshot.get(status)
        if screenshot_path and os.path.exists(screenshot_path):
            rep.extras = getattr(rep, "extras", [])
            rep.extras.append(extras.image(screenshot_path, mime_type='image/png'))
    
    # Extract failure reason
    failure_reason = ""
    if rep.failed and rep.longrepr:
        # Get the assertion error message more reliably
        longrepr_str = str(rep.longrepr)
        
        # Try to extract just the assertion message
        if "AssertionError: " in longrepr_str:
            # Get text after "AssertionError: "
            failure_reason = longrepr_str.split("AssertionError: ")[-1].split('\n')[0].strip()
        elif "assert " in longrepr_str.lower():
            # Extract the assert line
            lines = longrepr_str.split('\n')
            for line in lines:
                if 'assert' in line.lower() and '==' in line:
                    failure_reason = line.strip()
                    break
        
        # If still empty, get the last non-empty line
        if not failure_reason:
            lines = [line.strip() for line in longrepr_str.split('\n') if line.strip()]
            failure_reason = lines[-1] if lines else "Test failed"
        
        # Limit length for display
        if len(failure_reason) > 150:
            failure_reason = failure_reason[:150] + "..."
    
    # Store test result data with item names
    test_result = {
        'test_id': test_params.get('test_id', 'N/A'),
        'discount': test_params.get('discount', 'N/A'),
        'Chocolate Crepe Cake': test_params.get('qty1', '0'),
        'Cream Puffs': test_params.get('qty2', '0'),
        'Hot Chocolate': test_params.get('qty3', '0'),
        'Japanese Cheesecake': test_params.get('qty4', '0'),
        'Macarons': test_params.get('qty5', '0'),
        'Matcha Latte': test_params.get('qty6', '0'),
        'Cloud Sundae': test_params.get('qty7', '0'),
        'Tiramisu Cup': test_params.get('qty8', '0'),
        'expected': test_params.get('expected', 'N/A'),
        'actual': getattr(test_instance, '_actual_value', 'N/A') if test_instance else 'N/A',
        'status': 'PASSED' if rep.passed else ('FAILED' if rep.failed else 'SKIPPED'),
        'duration': f"{getattr(rep, 'duration', 0.0):.2f}s",
        'screenshot': os.path.basename(screenshot_path) if screenshot_path else None,
        'screenshot_path': screenshot_path,
        'failure_reason': failure_reason
    }
    
    test_results.append(test_result)

# Session start time 
def pytest_sessionstart(session):
    global start_time
    start_time = datetime.now()

# Session end time and final duration
@pytest.hookimpl(optionalhook=True)
def pytest_sessionfinish(session, exitstatus):
    global start_time
    if start_time:
        end_time = datetime.now()
        session_duration = (end_time - start_time).total_seconds()
        # Store in config metadata
        if hasattr(session.config, '_metadata'):
            session.config._metadata['Session Start'] = start_time.strftime("%Y-%m-%d %H:%M:%S")
            session.config._metadata['Session End'] = end_time.strftime("%Y-%m-%d %H:%M:%S")
            session.config._metadata['Total Duration'] = f"{session_duration:.2f}s"

# Metadata
def pytest_configure(config):
    if hasattr(config, "_metadata"):
        config._metadata['Project'] = 'Software Testing and Reliability Project'
        config._metadata['Browser'] = 'Firefox'
        config._metadata['Execution Time'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

# HTML report title
@pytest.hookimpl(optionalhook=True)
def pytest_html_report_title(report):
    report.title = "Strawberry Secret Selenium Test Report"

# Hide default results table headers and rows
@pytest.hookimpl(optionalhook=True)
def pytest_html_results_table_header(cells):
    cells.clear()

@pytest.hookimpl(optionalhook=True)
def pytest_html_results_table_row(report, cells):
    cells.clear()

# Summary with custom table
@pytest.hookimpl(optionalhook=True)
def pytest_html_results_summary(prefix, summary, postfix):
    total_tests = sum(test_stats.values())
    pass_rate = (test_stats['passed'] / total_tests * 100) if total_tests > 0 else 0

    # Load external CSS
    custom_css = load_custom_css()
    css_link = f'<style>{custom_css}</style>' if custom_css else '<link rel="stylesheet" href="report_styles.css">'

    # Build custom test results table
    table_rows = ""
    for result in test_results:
        status_class = 'status-pass' if result['status'] == 'PASSED' else 'status-fail'
        row_style = 'background-color:#f0f9ff; border-left:4px solid #28a745;' if result['status'] == 'PASSED' else 'background-color:#fff5f5; border-left:4px solid #dc3545;'
        
        # Build input values string with item names
        inputs = f"""<div style='line-height:1.8; font-size:12px;'>
        Chocolate Crepe Cake: {result['Chocolate Crepe Cake']}, Cream Puffs: {result['Cream Puffs']}<br>
        Hot Chocolate: {result['Hot Chocolate']}, Japanese Cheesecake: {result['Japanese Cheesecake']}<br>
        Macarons: {result['Macarons']}, Matcha Latte: {result['Matcha Latte']}<br>
        Cloud Sundae: {result['Cloud Sundae']}, Tiramisu Cup: {result['Tiramisu Cup']}
        </div>"""
        
        # Screenshot column with better styling
        screenshot_html = f'<a href="{result["screenshot_path"]}" target="_blank"><img src="{result["screenshot_path"]}" style="max-width:160px; max-height:110px; cursor:pointer; border-radius:6px;" /></a>' if result['screenshot'] else '<span style="color:#999;">No Screenshot</span>'
        
        # Status badge
        status_badge = f'<span class="{status_class}">{result["status"]}</span>'
        
        # Failure reason (only for failed tests)
        failure_html = f'<div style="color:#dc3545; font-size:11px; margin-top:8px; padding:8px; background:#fff5f5; border-radius:4px; border-left:3px solid #dc3545;"><strong>⚠ Failure:</strong> {result["failure_reason"]}</div>' if result['status'] == 'FAILED' else ''
        
        table_rows += f"""
        <tr style="{row_style}">
            <td style="text-align:center; font-weight:bold; font-size:15px; color:#495057;">{result['test_id']}</td>
            <td style="text-align:center; font-size:13px;">{status_badge}</td>
            <td style="text-align:center; font-weight:600; font-size:13px; color:#6c757d;">{result['discount']}</td>
            <td style="font-size:12px; color:#495057;">{inputs}</td>
            <td style="text-align:center; font-weight:bold; color:#28a745; font-size:14px;">{result['expected']}</td>
            <td style="text-align:center; font-weight:bold; color:#007bff; font-size:14px;">{result['actual']}</td>
            <td style="text-align:center; color:#6c757d; font-weight:600; font-size:13px;">{result['duration']}</td>
            <td style="text-align:center; padding:10px;">{screenshot_html}{failure_html}</td>
        </tr>
        """

    # Calculate session duration
    session_duration = (datetime.now() - start_time).total_seconds() if start_time else total_duration
    
    summary_html = f"""
    {css_link}
    
    <style>
        /* Hide pytest's report generated line */
        body > p:first-of-type {{
            display: none !important;
        }}
        
        /* Hide only pytest's default elements */
        #results-table, #results-table-head {{
            display: none !important;
        }}
        
        /* Hide metadata/environment table */
        #environment {{
            display: none !important;
        }}
        
        /* Hide all h2 elements that are direct children of body */
        body > h2 {{
            display: none !important;
        }}
        
        /* Show our custom h2 inside report-container */
        .report-container h2 {{
            display: block !important;
        }}
        
        /* Center align title */
        h1 {{
            text-align: center !important;
            margin: 20px 0 !important;
        }}
    </style>
    
    <script>
        // Hide Environment and Summary headings with JavaScript
        document.addEventListener('DOMContentLoaded', function() {{
            const headings = document.querySelectorAll('h2');
            headings.forEach(function(heading) {{
                const text = heading.textContent.trim();
                if (text === 'Environment' || text === 'Summary') {{
                    heading.style.display = 'none';
                }}
            }});
        }});
    </script>
    
    <div class="report-container">
        <div class="dashboard">
            <div class="metric-card metric-total">
                <div class="metric-label">Total Tests</div>
                <div class="metric-value">{total_tests}</div>
            </div>
            <div class="metric-card metric-passed">
                <div class="metric-label">Passed</div>
                <div class="metric-value">{test_stats['passed']}</div>
            </div>
            <div class="metric-card metric-failed">
                <div class="metric-label">Failed</div>
                <div class="metric-value">{test_stats['failed']}</div>
            </div>
            <div class="metric-card">
                <div class="metric-label">Execution Metrics</div>
                <table class="metrics-table">
                    <tr>
                        <td class="metric-name">Duration:</td>
                        <td class="metric-data">{session_duration:.2f}s</td>
                    </tr>
                    <tr>
                        <td class="metric-name">Avg/Test:</td>
                        <td class="metric-data">{(session_duration/total_tests) if total_tests > 0 else 0:.2f}s</td>
                    </tr>
                    <tr>
                        <td class="metric-name">Browser:</td>
                        <td class="metric-data">Firefox</td>
                    </tr>
                </table>
            </div>
        </div>

        <div class="pass-rate-container">
            <h3 class="section-title">Pass Rate: {pass_rate:.1f}%</h3>
            <div class="pass-rate-bar">
                <div class="pass-rate-fill" style="width:{pass_rate}%;">
                    {pass_rate:.1f}%
                </div>
            </div>
        </div>
        
        <h2>Test Results Details</h2>
        <table>
            <thead>
                <tr>
                    <th>Test ID</th>
                    <th>Status</th>
                    <th>Discount</th>
                    <th>Input Values</th>
                    <th>Expected</th>
                    <th>Actual</th>
                    <th>Duration</th>
                    <th>Screenshot & Details</th>
                </tr>
            </thead>
            <tbody>
                {table_rows}
            </tbody>
        </table>
    </div>
    """

    prefix.clear()
    prefix.append(summary_html)
    summary.clear()
    postfix.clear()