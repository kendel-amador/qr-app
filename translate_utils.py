from googletrans import Translator

translator = Translator()

def traducir_lista(lista, src='zh-cn', dest='es'):
    return [translator.translate(text, src=src, dest=dest).text for text in lista]