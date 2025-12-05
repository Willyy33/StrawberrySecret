import pytest
from pytest_html import extras
import os
from datetime import datetime

# Global counters
test_stats = {"passed": 0, "failed": 0, "skipped": 0}
total_duration = 0.0
start_time = None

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

    # Attach screenshot
    test_instance = getattr(item, "instance", None)
    if test_instance and hasattr(test_instance, "_last_screenshot"):
        status = "passed" if rep.passed else "failed"
        screenshot_path = test_instance._last_screenshot.get(status)
        if screenshot_path and os.path.exists(screenshot_path):
            rep.extras = getattr(rep, "extras", [])
            rep.extras.append(extras.image(screenshot_path, mime_type='image/png'))

# Session start time 
def pytest_sessionstart(session):
    global start_time
    start_time = datetime.now()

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

# Execution Time column 
@pytest.hookimpl(optionalhook=True)
def pytest_html_results_table_header(cells):
    cells.insert(1, '<th class="sortable time" data-column-type="time">Duration</th>')

@pytest.hookimpl(optionalhook=True)
def pytest_html_results_table_row(report, cells):
    duration = getattr(report, 'duration', 0.0)
    cells.insert(1, f'<td class="col-time">{duration:.2f}s</td>')
    
    # Enhanced row styling based on outcome
    if report.outcome == 'failed':
        for i, cell in enumerate(cells):
            cells[i] = cell.replace('<td', '<td style="background-color:#fee; border-left:4px solid #dc3545;"')
    elif report.outcome == 'passed':
        for i, cell in enumerate(cells):
            cells[i] = cell.replace('<td', '<td style="border-left:4px solid #28a745;"')
    elif report.outcome == 'skipped':
        for i, cell in enumerate(cells):
            cells[i] = cell.replace('<td', '<td style="background-color:#fff9e6; border-left:4px solid #ffc107;"')

# Load custom CSS
def load_custom_css():
    css_path = os.path.join(os.path.dirname(__file__), 'report_styles.css')
    if os.path.exists(css_path):
        with open(css_path, 'r') as f:
            return f.read()
    return ""

# Summary
@pytest.hookimpl(optionalhook=True)
def pytest_html_results_summary(prefix, summary, postfix):
    total_tests = sum(test_stats.values())
    pass_rate = (test_stats['passed'] / total_tests * 100) if total_tests > 0 else 0
    
    # Determine overall status
    if test_stats['failed'] == 0:
        status_badge = '<span class="status-badge status-success">✓ ALL PASSED</span>'
    else:
        status_badge = '<span class="status-badge status-failed">✗ TESTS FAILED</span>'

    # Load external CSS
    custom_css = load_custom_css()
    css_link = f'<style>{custom_css}</style>' if custom_css else '<link rel="stylesheet" href="report_styles.css">'

    summary_html = f"""
    {css_link}
    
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
            <table class="metrics-table" style="width: 100%; margin-top: 15px;">
                <tr>
                    <td class="metric-name" style="padding: 5px 0;">Total Duration:</td>
                    <td class="metric-data" style="text-align: right; font-weight: bold;">{total_duration:.2f}s</td>
                </tr>
                <tr>
                    <td class="metric-name" style="padding: 5px 0;">Average per Test:</td>
                    <td class="metric-data" style="text-align: right; font-weight: bold;">{(total_duration/total_tests) if total_tests > 0 else 0:.2f}s</td>
                </tr>
                <tr>
                    <td class="metric-name" style="padding: 5px 0;">Browser:</td>
                    <td class="metric-data" style="text-align: right; font-weight: bold;">Firefox</td>
                </tr>
            </table>
            </div>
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
    """

    prefix.append(summary_html)