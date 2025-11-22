from googletrans import Translator
import time

translator = Translator()

try:
    print("Testing detection...")
    start = time.time()
    result = translator.detect("Hola mundo")
    print(f"Detection result: {result.lang}, took {time.time() - start:.2f}s")
except Exception as e:
    print(f"Detection error: {e}")

try:
    print("Testing translation...")
    start = time.time()
    result = translator.translate("Hello world", dest='es')
    print(f"Translation result: {result.text}, took {time.time() - start:.2f}s")
except Exception as e:
    print(f"Translation error: {e}")
