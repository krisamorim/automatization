import sys
import time
import pyautogui
import dadosSensiveis
import pyperclip

# Dicionário mapeando os parâmetros para os textos correspondentes
COMMANDS = {
    "n": dadosSensiveis.nome,
    "no": dadosSensiveis.nome,
    "em": dadosSensiveis.email,
    "mob": dadosSensiveis.mobile,
    "lkd": dadosSensiveis.linkedin,
    "cvpt": dadosSensiveis.cvpt,
    "nerd": "nerd",
}

def main():
    # Verifica se o usuário passou algum parâmetro
    if len(sys.argv) < 2:
        print("Erro: Forneça um parâmetro. Exemplo: auto_type n")
        sys.exit(1)

    arg = sys.argv[1].lower()

    #se o arg for igual a "nerd" então digitar nome, pressioanr tab, digitar mobile, pressionar tab, digitar email
    if arg == "nerd":
        pyautogui.hotkey('alt', 'tab')  # Alterna para a próxima janela
        
        pyperclip.copy(dadosSensiveis.nome)  # Copia o nome para a área de transferência
        time.sleep(.3)
        pyautogui.hotkey('ctrl', 'v')  # Cola o nome
        time.sleep(0.5)
        pyautogui.press('tab')  # Pressiona Tab

        pyperclip.copy(dadosSensiveis.mobile)  # Copia o mobile para a área de transferência
        time.sleep(.3)
        pyautogui.hotkey('ctrl', 'v')  # Cola o mobile
        time.sleep(0.5)
        pyautogui.press('tab')  # Pressiona Tab

        pyperclip.copy(dadosSensiveis.email)  # Copia o email para a área de transferência
        time.sleep(.3)
        pyautogui.hotkey('ctrl', 'v')  # Cola o email
        pyautogui.press('tab')  # Pressiona Tab

        pyautogui.write("São Paulo-SP")

    if arg in COMMANDS:
        text_to_type = COMMANDS[arg]

        pyautogui.hotkey('alt', 'tab')  # Alterna para a próxima janela
        
        pyperclip.copy(text_to_type)# Copia o texto com acentos para a área de transferência

        time.sleep(1)
        pyautogui.hotkey('ctrl', 'v')
    else:
        print(f"Parâmetro inválido: '{arg}'. Opções válidas: n, no, em")

if __name__ == "__main__":
    main()