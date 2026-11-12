from io import BytesIO
import pyautogui
import win32clipboard

#posição do mouse no navegador
navegador = (1004, 1176)  # Exemplo de posição do navegador

#posição do mouse linux
linux = (1224, 1176)  # Exemplo de posição do Linux


def copiar_imagem_clipboard(img):
    # Converte a imagem para o formato BMP (excluindo o cabeçalho de 14 bytes) exigido pelo clipboard do Windows
    output = BytesIO()
    img.convert("RGB").save(output, "BMP")
    data = output.getvalue()[14:]
    output.close()

    # Abre o clipboard, limpa e injeta os dados da imagem
    win32clipboard.OpenClipboard()
    win32clipboard.EmptyClipboard()
    win32clipboard.SetClipboardData(win32clipboard.CF_DIB, data)
    win32clipboard.CloseClipboard()

#clicar no linux
pyautogui.click(linux)
pyautogui.sleep(2)

# Captura um print da tela
screenshot = pyautogui.screenshot()

# Salva a imagem real no clipboard
copiar_imagem_clipboard(screenshot)
print("Print da tela capturado e armazenado no clipboard como imagem.")
pyautogui.sleep(2)

#clicar no navegador
pyautogui.click(navegador)
pyautogui.sleep(2)

# Executa o comando Ctrl+V para colar a imagem do clipboard
pyautogui.hotkey('ctrl', 'v')
pyautogui.sleep(4)
pyautogui.press('enter')  # Pressiona Enter para confirmar a ação, se necessário