import logging
import jwt
import requests
import time
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes, MessageHandler, filters

SERVICE_ACCOUNT_ID = "ajekiek73c6hbkgntd3n"
KEY_ID = "ajevfijkqg2bepdepd2p"
PRIVATE_KEY = """-----BEGIN PRIVATE KEY-----MIIEvQIBADANBgkqhkiG9w0BAQEFAASCBKcwggSjAgEAAoIBAQD2QftC1hdSgIbAHzzrtSkDMQ3YYsIXklRknL0LE3pIK5ZCrkQwFQ8BXQL8RPGHzI5XY6l+IFVJdofGcq61+yYBz6ZNV0LSzBJ0Xm4HyhX9sAWJYuTN22Nwvg3C5zxLnCKn/xWX1ziyZOZzDLbypfF/HCd7PnB24Y8sL26sDlNB9IJCXDo+IjDdx9CC6VAdRVJeL7Y64RDG5JT0TLoG4R0AkLWfrJmapPJiy5KQa/m9CM96XdzOUiKoElyZ3cH04XB7OhUuuCTy1RKFxEtnKjGFyRxjFN36uT0NDxa27iNIQwX3h68sKj47w0Pn0+dJ/U6eTPsCqJsTxMCAN9s0CNF9AgMBAAECggEAHS9Oruoek3mF/sj0+F5dAPLUWDvEEvUVqWLmCKUDTgBUa4ypqiUkxR2X1/v3wAdfKz41fSwpz24Lw1oeGJUuOPK6G9pmogLrgP0b/zJVDt7ImTKuOTNyAo+To/CxtahIdy6FCZzJLGNG6IWuPO2rxEu65iFNRNmQlUT90chU17D+JzoLL4EVNPx8SMdnswCStUQlWNug/W7M7xPJzWd6RqGJ+5NxyBh2vbtXKogAQrlRj/VO4zlFTpd5lSgCCavEtDDjmnZ3PFxR62tMB4gPozT5k1gQYj5iO86upyJazC80HW5WGaPUOpH2kiznTi33y3yhoNdtaeLenrv4bOpjRQKBgQD5lxCYyG0e/cLtzMLsR5ut7cQ7wK28AfZpofBQwRQIcXK3dsn+ydh3XcXm5lYuo2cEU6acDg+Ei5zXpG9JaTRWHHELzwcRz/w2/jZsdn9jMvvRJOc7m0JpaDZUgrHE8MfaEE5G6Wq3O/7aV6vo0es7xBPNuVSVzaLnS7zY5U/7KwKBgQD8lQIM7JXEcymYFNqqSiJZ7AZFaWRIHFBpKJwgdTAzkh9jze8/5O3f1nJxGUlZfwfccjLKvKEhGTx1vk2SCMP/cXys1/XW0zsAyGmIwWZPQQQt7lQCNdfpOfXY2oTANwxqiggU5+E/7Jx10dRst6QvnIqNHlBJp9DysjQKfD7x9wKBgQCzuawh2HF7V4/+XOwf6JCZ9hTQUjbIo0ElX48FF4OtcMQCiG98ISzXB5dyZXq5qsCLxRC8XwOdlksinS3l1vPw7hoZPsMAeJxNnVDjWZDxhcz/FWvM6EgyTvCQemw4PIos5ID5XyuRNoqV/3uy8zZImzEHeuUF2kXr+AXMyZOGcQKBgBLrYmzvZ8SAT9RJc5uf0/TiXhHi9BUGses+lHtF6+dhAaLrMQmbL0o9+PKJz1m5zy/vCejvui4Ngt7a81qF95BxwsH7pzmBNwE3Adixi+VR3GtIV9iWiea5ZbXpoFn5hZ+RWUufltq/8XRN1FiUZOMAGcy6QY9S167mNEm4xso/AoGAROBZlSZJYiwEaexe6EWB0+OWEYq41EBcMO5qYMA8XrfI+0RAIX55MuO8upKVYSaVk7dvIe5Kblek0/rUkxZHB5pxRkSB9LcjYfBZJebrMgnCKBVYKmUfCxNXbuV+/lgr8dy4S/ORSzBrSnCFASNZLqww9pW/qcO4zm5GTQgOJ/s=-----END PRIVATE KEY-----"""

FOLDER_ID = "b1g428h84tl6jfft0ga2"
TELEGRAM_TOKEN = "8315766966:AAH_CoQRnwz6RhLHfD1EkZ8sZuVpSjnTdpo"


# Настройка логирования
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)


class YandexGPTBot:
    def __init__(self):
        self.iam_token = None
        self.token_expires = 0

    def get_iam_token(self):
        """Получение IAM-токена (с кэшированием на 1 час)"""
        if self.iam_token and time.time() < self.token_expires:
            return self.iam_token

        try:
            now = int(time.time())
            payload = {
                'aud': 'https://iam.api.cloud.yandex.net/iam/v1/tokens',
                'iss': SERVICE_ACCOUNT_ID,
                'iat': now,
                'exp': now + 360
            }

            encoded_token = jwt.encode(
                payload,
                PRIVATE_KEY,
                algorithm='PS256',
                headers={'kid': KEY_ID}
            )

            response = requests.post(
                'https://iam.api.cloud.yandex.net/iam/v1/tokens',
                json={'jwt': encoded_token},
                timeout=10
            )

            if response.status_code != 200:
                raise Exception(f"Ошибка генерации токена: {response.text}")

            token_data = response.json()
            self.iam_token = token_data['iamToken']
            self.token_expires = now + 3500  # На 100 секунд меньше срока действия

            logger.info("IAM token generated successfully")
            return self.iam_token

        except Exception as e:
            logger.error(f"Error generating IAM token: {str(e)}")
            raise

    def ask_gpt(self, question):
        """Запрос к Yandex GPT API"""
        try:
            iam_token = self.get_iam_token()

            headers = {
                'Content-Type': 'application/json',
                'Authorization': f'Bearer {iam_token}',
                'x-folder-id': FOLDER_ID
            }

            data = {
                "modelUri": f"gpt://{FOLDER_ID}/yandexgpt-lite",
                "completionOptions": {
                    "stream": False,
                    "temperature": 0.6,
                    "maxTokens": 2000
                },
                "messages": [
                    {
                        "role": "user",
                        "text": question
                    }
                ]
            }

            response = requests.post(
                'https://llm.api.cloud.yandex.net/foundationModels/v1/completion',
                headers=headers,
                json=data,
                timeout=30
            )

            if response.status_code != 200:
                logger.error(f"Yandex GPT API error: {response.text}")
                raise Exception(f"Ошибка API: {response.status_code}")

            return response.json()['result']['alternatives'][0]['message']['text']

        except Exception as e:
            logger.error(f"Error in ask_gpt: {str(e)}")
            raise


# Создаем экземпляр бота
yandex_bot = YandexGPTBot()


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /start"""
    await update.message.reply_text(
        "Привет! Я бот для работы с Yandex GPT. Просто напиши мне свой вопрос"
    )


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработка текстовых сообщений"""
    user_message = update.message.text

    if not user_message.strip():
        await update.message.reply_text("Пожалуйста, введите вопрос")
        return

    try:
        # Показываем статус "печатает"
        await context.bot.send_chat_action(
            chat_id=update.effective_chat.id,
            action="typing"
        )

        response = yandex_bot.ask_gpt(user_message)
        await update.message.reply_text(response)

    except Exception as e:
        logger.error(f"Error handling message: {str(e)}")
        await update.message.reply_text(
            "Извините, произошла ошибка при обработке вашего запроса. "
            "Пожалуйста, попробуйте позже."
        )


async def error_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик ошибок"""
    logger.error(f"Update {update} caused error {context.error}")
    if update and update.effective_message:
        await update.effective_message.reply_text(
            "Произошла ошибка. Пожалуйста, попробуйте позже."
        )


def main():
    """Основная функция"""
    try:
        # Проверяем возможность генерации токена при запуске
        yandex_bot.get_iam_token()
        logger.info("IAM token test successful")

        application = Application.builder().token(TELEGRAM_TOKEN).build()

        application.add_handler(CommandHandler("start", start))
        application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
        application.add_error_handler(error_handler)

        logger.info("Бот запускается...")
        application.run_polling()

    except Exception as e:
        logger.error(f"Failed to start bot: {str(e)}")


if __name__ == "__main__":
    main()