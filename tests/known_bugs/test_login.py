import allure
import pytest

from tests.support.asserts import assert_validation_error

pytestmark = [allure.epic("BookShelf API"), allure.feature("Вход")]


@allure.title("Вход: пароль короче 8 символов - ошибка 422 по полю password")
@pytest.mark.known_bug
@pytest.mark.req("BS-12")
@pytest.mark.parametrize("password", ["", "a", "abcdefg"], ids=["length-0", "length-1", "length-7"])
def test_short_password_rejected(api, password):
    response = api.login("autotest_login_user", password)

    assert_validation_error(response, "password")
