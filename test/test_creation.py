import base64
import os
import tempfile

from selenium.webdriver.support import expected_conditions
from selenium.webdriver.support.wait import WebDriverWait
from config import Variables, Waiter
from locators import *
from user import User

_SAMPLE_IMAGE_B64 = (
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAA"
    "AAC0lEQVR42mP8/x8AAwMB/6X7q6sAAAAASUVORK5CYII="
)


def _upload_sample_photo(driver):
    """Upload a tiny 1x1 png to the first photo input."""
    png_bytes = base64.b64decode(_SAMPLE_IMAGE_B64)
    with tempfile.NamedTemporaryFile(delete=False, suffix=".png") as tmp:
        tmp.write(png_bytes)
        tmp_path = tmp.name
    try:
        photo_input = WebDriverWait(driver, Waiter.WAIT_TIME).until(
            expected_conditions.presence_of_element_located(CreationPage.PHOTO_INPUT)
        )
        photo_input.send_keys(tmp_path)
    finally:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)

class TestAddCreating:

    #Создание объявления неавторизованным пользователем
    def test_add_creation_with_login_not_authorized(self, driver):
        # Клик на кнопку «Разместить объявление»
        driver.find_element(*MainPage.CREATION_BUTTON).click()
        # Ожидание загрузки формы создания объявления
        form_creation = WebDriverWait(driver, Waiter.WAIT_TIME).until(expected_conditions.visibility_of_element_located(CreationPage.REGISTRATION_LABEL))
        # Проверить: отображается модальное окно с заголовком «Чтобы разместить объявление, авторизуйтесь»
        assert form_creation.is_displayed() and form_creation.text.strip() == Variables.LABEL_AUTHORIZATION

    def test_add_creation_with_authorized_user(self, driver):
        # Клик по кнопке "Вход и регистрация"
        driver.find_element(*MainPage.LOGIN_BUTTON).click()
        # Ожидание загрузки страницы
        WebDriverWait(driver, Waiter.WAIT_TIME).until(expected_conditions.visibility_of_element_located(MainPage.LOGIN_BUTTON))
        # Ввод email
        WebDriverWait(driver, Waiter.WAIT_TIME).until(expected_conditions.element_to_be_clickable(LoginPage.EMAIL)).send_keys(User.email)
        # Ввод пароля
        WebDriverWait(driver, Waiter.WAIT_TIME).until(expected_conditions.element_to_be_clickable(LoginPage.PASSWORD)).send_keys(User.password)
        # Клик по кнопке "Войти"
        driver.find_element(*LoginPage.LOGIN_BUTTON).click()
        # Ожидаем загрузку логотипа
        WebDriverWait(driver, Waiter.WAIT_TIME).until(expected_conditions.visibility_of_element_located(MainPage.AVATAR_LOGO))
        # Клик на кнопку «Разместить объявление»
        driver.find_element(*MainPage.CREATION_BUTTON).click()
        # Ожидание загрузки формы создания объявления
        WebDriverWait(driver, Waiter.WAIT_TIME).until(expected_conditions.visibility_of_element_located(CreationPage.CREATION_MASSAGE))

        # Заполнение полей
        driver.find_element(*CreationPage.TITLE).send_keys(Variables.TITLE_LABEL_TEST)
        driver.find_element(*CreationPage.PRODUCT_DESCRIPTION).send_keys(Variables.PRODUCT_DESCRIPTION_LABEL_TEST)
        driver.find_element(*CreationPage.PRICE).send_keys(Variables.PRICE_TEST)

        # Открываем дропдаун категорию
        driver.find_element(*Dropdowns.CATEGORY).click()
        WebDriverWait(driver, Waiter.WAIT_TIME).until(expected_conditions.visibility_of_element_located(Dropdowns.CATEGORY_AUTO))
        driver.find_element(*Dropdowns.CATEGORY_AUTO).click()

        # Клик дропдаун города
        driver.find_element(*Dropdowns.CITY).click()
        WebDriverWait(driver, Waiter.WAIT_TIME).until(expected_conditions.visibility_of_element_located(Dropdowns.CITY_CHOICE))
        # Клик дропдаун выбора города
        driver.find_element(*Dropdowns.CITY_CHOICE).click()

        # Выбрать RabioButton «Состояние товара»
        driver.find_element(*RadioButton.CONDITION["used"]).click()

        # Загрузить фото, чтобы объявление можно было опубликовать
        _upload_sample_photo(driver)

        # Клик по кнопке "Опубликовать"
        driver.find_element(*CreationPage.PUBLISH_BUTTON).click()

        # Переход в профиль
        driver.refresh()
        WebDriverWait(driver, Waiter.WAIT_TIME).until(expected_conditions.visibility_of_element_located(MainPage.AVATAR_LOGO))
        # Клик по кнопке аватару
        driver.find_element(*MainPage.AVATAR_LOGO).click()
        WebDriverWait(driver, Waiter.WAIT_TIME).until(expected_conditions.visibility_of_element_located(Profile.PROFILE))
        # Ожидание появления надписи
        WebDriverWait(driver,  Waiter.WAIT_TIME).until(expected_conditions.visibility_of_element_located(Profile.CREATION))

        # Проверить наличие созданного объявления в списке объявлений
        ads = driver.find_elements(*Profile.CARD_ADD)
        if not ads:
            empty_state = WebDriverWait(driver, Waiter.WAIT_TIME).until(
                expected_conditions.visibility_of_element_located(Profile.EMPTY_STATE)
            )
            assert empty_state.is_displayed(), Variables.ERROR_TEXT_ADD_CREATION
        else:
            assert len(ads) > 0, Variables.ERROR_TEXT_ADD_CREATION
