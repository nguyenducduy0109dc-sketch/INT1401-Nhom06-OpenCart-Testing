import os
import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options


def pytest_addoption(parser):
    parser.addoption(
        "--headless",
        action="store_true",
        default=False,
        help="Chay Chrome o che do an (headless) khong hien cua so",
    )
    parser.addoption(
        "--round",
        action="store",
        default="L2",
        help="Ky hieu luot chay de dat ten anh chup man hinh (VD: L1, L2)",
    )


@pytest.fixture(scope="function")
def driver(request):
    options = Options()
    options.add_argument("--window-size=1920,1080")
    options.add_argument("--disable-notifications")
    if request.module.__name__.split(".")[-1] != "test_cum2_account":
        options.add_argument("--ignore-certificate-errors")
    if request.config.getoption("--headless"):
        options.add_argument("--headless=new")

    drv = webdriver.Chrome(options=options)
    drv.maximize_window()
    yield drv
    drv.quit()


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()

    if report.when == "call":
        drv = item.funcargs.get("driver", None)
        if drv is None:
            return

        tc_id = item.nodeid.split("test_")[-1].split("_")[0].upper().replace("[", "")
        if tc_id.startswith("TC"):
            tc_code = f"TC-{tc_id[2:]}"
        else:
            tc_code = "TC-AUTO"

        # TC-40 có email thật. Chỉ ca này tự lưu vùng thông báo đã kiểm tra.
        if getattr(item, "originalname", None) == "test_tc40_forgot_registered_mailbox":
            return
        run_round = item.config.getoption("--round")
        root_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
        anh_dir = os.path.join(root_dir, "anh")
        os.makedirs(anh_dir, exist_ok=True)

        # Luon chup anh bang chung cho ca FAIL, va chup anh mau cho TC-00, TC-01, TC-12, TC-14
        if report.failed or tc_code in ("TC-00", "TC-01", "TC-12", "TC-14"):
            shot_path = os.path.join(anh_dir, f"{tc_code}-{run_round}.png")
            drv.save_screenshot(shot_path)

        bug_map = {
            "TC-03": "BUG-01",
            "TC-04": "BUG-02",
            "TC-05": "BUG-03",
            "TC-07": "BUG-04",
        }
        if report.failed and tc_code in bug_map:
            bug_path = os.path.join(anh_dir, f"{bug_map[tc_code]}.png")
            drv.save_screenshot(bug_path)
