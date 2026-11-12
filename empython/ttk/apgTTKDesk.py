import pyautogui
from time import sleep
tresPontinhosTELANOTEBOOK = [2286,209]
deletarTELANOTEBOOK = [2130,435]
print("Iniciando programa em 2 seg...")
sleep(2)
contador = 0

while True:
    # clicando em 3 pontinhos 
    pyautogui.moveTo(tresPontinhosTELANOTEBOOK[0], tresPontinhosTELANOTEBOOK[1], duration=1)
    pyautogui.click()
    sleep(.2)

    #clicando em excluir 
    pyautogui.moveTo(deletarTELANOTEBOOK[0], deletarTELANOTEBOOK[1],duration=0.5)
    pyautogui.click()
    
    contador += 1

    #Quantidade de vezes realizadas
    print(f"Quantidade de vezes realizadas: {contador}", end='\r')

    #se contador igual a multiplo de 10 agaurdar 3 segundos
    if contador % 10 == 0:
        pyautogui.hotkey('alt', 'tab')
        
        # #perguntar se deseja encerrar o programa
        # resposta = input("Deseja encerrar o programa? (s/n): ")
        # if resposta == 's':
        #     print("Programa encerrado.")
        #     break
        print("Aguardando 4 segundos...")
        sleep(4)
