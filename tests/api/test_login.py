import allure
import pytest

from tests.support.asserts import assert_status

pytestmark = [allure.epic("BookShelf API"), allure.feature("Вход")]


@allure.title("Вход: пароль длиной не менее 8 символов - статус ok")
@pytest.mark.req("BS-12")
@pytest.mark.parametrize("password", ["abcdefgh", "abcdefghi", "abcdefghijklmnop"],
                         ids=["length-8", "length-9", "length-16"])
def test_valid_password_accepted(api, password):
    response = api.login("autotest_login_user", password)

    assert_status(response, 200)
    assert response.json()["status"] == "ok"
