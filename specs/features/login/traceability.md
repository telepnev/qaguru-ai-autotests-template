# Трассировка требований

| Требование | Критерий приёмки | Тест-кейс   | Автотест      |
| ---------- | ---------------- | ----------- | ------------- |
| BS-12      | AC-01            | TD-LOGIN-01 | `tests/known_bugs/test_login.py::test_short_password_rejected[length-0]` |
| BS-12      | AC-02            | TD-LOGIN-02 | `tests/known_bugs/test_login.py::test_short_password_rejected[length-1]` |
| BS-12      | AC-03            | TD-LOGIN-03 | `tests/known_bugs/test_login.py::test_short_password_rejected[length-7]` |
| BS-12      | AC-04            | TD-LOGIN-04 | `tests/api/test_login.py::test_valid_password_accepted[length-8]` |
| BS-12      | AC-05            | TD-LOGIN-05 | `tests/api/test_login.py::test_valid_password_accepted[length-9]` |
| BS-12      | AC-06            | TD-LOGIN-06 | `tests/api/test_login.py::test_valid_password_accepted[length-16]` |
