from DrissionPage import ChromiumPage, ChromiumOptions
from uuid import uuid4
import time as time_module
from time import sleep

global contador
contador = 1

def esperar_carregando():
    print(f'Debug : ESPERANDO PAGINA CARREGAR')
    
    timeout = 5 * 60  # 5 minutos em segundos
    start_time = time_module.time()  # Marca o tempo inicial

    try:
        sleep(5)  # Aguarda um tempo inicial
        loading_element = page.ele('xpath://*[@id="bloqueio-tela"]')

        while True:
            is_hidden = 'ng-hide' in loading_element.attr('class')
            if is_hidden:
                print('SUMIU')
                break

            if time_module.time() - start_time > timeout:
                print('Tempo limite atingido!')
                break

            sleep(1)  # Evita um loop muito agressivo

    except Exception as e:
        print(f'Erro ao esperar carregamento: {e}')

def iniciar_sessao():
    user_data_dir = f"C:\\Temp\\chrome_profile_{uuid4().hex[:8]}"
    co = ChromiumOptions()
    co.set_browser_path(r"C:\Program Files\Google\Chrome\Application\chrome.exe")
    co.set_argument(f'--user-data-dir={user_data_dir}')
    co.set_argument('--no-first-run')
    co.set_argument('--no-default-browser-check')
    co.set_argument('--start-maximized')
    

    # Sempre uma sessão nova para trocar de client cert com segurança
    pg = ChromiumPage(addr_or_opts=co)
    pg.set.when_download_file_exists('skip')
    pg.get('https://agnet.fazenda.df.gov.br/')
    
    global page
    page = pg  # mantém compatibilidade com seus helpers que usam 'page' global
    
    botao_area_restrita = page.ele('xpath://*[@id="primary-menu"]/li[3]/a')
    botao_area_restrita.click()
    
    esperar_carregando()
    area_principal_agencianet()

def area_principal_agencianet():
    global contador
    aviso_caixa_postal = page.ele('text: Marcar como LIDA(S) e acessar as funcionalidades do Agênci@Net;')
    
    if aviso_caixa_postal:
        print('EXISTE AVISO NA TELA, MARCANDO COMO LIDO')
        
        select_marcar_todos = page.ele('xpath:/html/body/div[5]/div/div/form/div/div/div[1]/ul/li[2]/input')
        select_marcar_todos.click()
        
        botao_ok = page.ele('xpath:/html/body/div[5]/div/div/form/div/p[9]/input')
        botao_ok.click()
    else:
        caixa_postal = page.ele('xpath://*[@id="boxMainMenu"]/span/a')
        caixa_postal.click()
        
    page.wait(3)  # espera um pouco para garantir que a ação foi processada
    
    cobranca = page.ele('xpath://*[@id="imprimir"]/div/ul/li[4]/a')
    cobranca.click()
    
    while True:
        try:
            print('ESPERANDO 5 SEGUNDOS PARA ORDENAR POR DATA DE LEITURA')
            # page.wait(1000000)
            
            data_leitura = page.ele('xpath://*[@id="imprimir"]/div/div/table/thead/tr/th[7]/a')
            data_leitura.click()
                                
            page.wait(3)  # espera um pouco para garantir que a ação foi processada
            data_leitura = page.ele('xpath://*[@id="imprimir"]/div/div/table/thead/tr/th[7]/a')
            data_leitura.click()  # Clica novamente para ordenar por data de leitura
            
            print('CLICOU PARA ORDENAR POR DATA DE LEITURA 2 VEZES')
            page.wait(3)  # espera um pouco para garantir que a ação foi processada
            
            page.ele(f'xpath://*[@id="imprimir"]/div/div/table/tbody[3]/tr[{contador}]').click()  # Clica no primeiro aviso da caixa postal
            print('clicou no primeiro aviso da caixa postal')
            page.wait(3)  # espera um pouco para garantir que a ação foi processada
        except:
            print('Erro ao clicar no aviso da caixa postal, reiniciando sessão')
            contador += 1
            page.quit()  # Encerra a sessão atual
            iniciar_sessao()  # Reinicia a sessão se houver um erro ao clicar
        try:
            page.back()  # Volta para a página anterior
        except:
            print('Erro ao voltar para a página anterior, reiniciando sessão')
            contador += 1
            page.quit()  # Encerra a sessão atual
            iniciar_sessao()  # Reinicia a sessão se houver um erro ao voltar
            
if __name__ == "__main__":
    iniciar_sessao()