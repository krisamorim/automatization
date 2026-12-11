import json
from pathlib import Path
from typing import Any
from yt_dlp import YoutubeDL
from yt_dlp.utils import DownloadError

PASTA_SCRIPT = Path(__file__).resolve().parent
ARQUIVO_REGISTROS = PASTA_SCRIPT / "registros_do_programa.json"
ARQUIVO_CAMINHO_LEGADO = PASTA_SCRIPT / "ultimo_caminho.json"

DESCRICOES_MODO: dict[str, str] = {
    "1": "Só áudio",
    "2": "Só vídeo (sem áudio)",
    "3": "Vídeo com áudio",
}


def _parse_resolucao(valor: Any) -> int | None:
    if valor is None or isinstance(valor, bool):
        return None
    if isinstance(valor, int):
        return valor if valor > 0 else None
    if isinstance(valor, str):
        limpo = valor.strip().lower().removesuffix("p")
        if limpo.isdigit() and int(limpo) > 0:
            return int(limpo)
    return None


def carregar_registros() -> dict[str, Any]:
    registros: dict[str, Any] = {
        "ultimo_caminho": None,
        "opcao_do_que_baixar": None,
        "resolução": None,
    }

    if ARQUIVO_REGISTROS.exists():
        try:
            dados = json.loads(ARQUIVO_REGISTROS.read_text(encoding="utf-8"))
            if isinstance(dados, dict):
                registros["ultimo_caminho"] = dados.get("ultimo_caminho")

                opcao = str(dados.get("opcao_do_que_baixar") or "").strip()
                if opcao in DESCRICOES_MODO:
                    registros["opcao_do_que_baixar"] = opcao

                res_bruta = dados.get("resolução")
                if res_bruta is None:
                    res_bruta = dados.get("resolucao")
                registros["resolução"] = _parse_resolucao(res_bruta)
        except (OSError, json.JSONDecodeError):
            pass

    if not registros["ultimo_caminho"] and ARQUIVO_CAMINHO_LEGADO.exists():
        try:
            dados_legado = json.loads(ARQUIVO_CAMINHO_LEGADO.read_text(encoding="utf-8"))
            if isinstance(dados_legado, dict) and dados_legado.get("ultimo_caminho"):
                registros["ultimo_caminho"] = dados_legado["ultimo_caminho"]
        except (OSError, json.JSONDecodeError):
            pass

    return registros


def salvar_registros(registros: dict[str, Any]) -> None:
    try:
        ARQUIVO_REGISTROS.write_text(
            json.dumps(registros, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
    except OSError as exc:
        print(f"Aviso: não foi possível salvar os registros ({exc}).")


def carregar_ultimo_caminho(registros: dict[str, Any]) -> Path:
    caminho_salvo = registros.get("ultimo_caminho")
    if caminho_salvo:
        try:
            return Path(str(caminho_salvo)).expanduser().resolve()
        except OSError:
            pass
    return Path.cwd().resolve()


def escolher_pasta_destino(registros: dict[str, Any]) -> Path:
    ultimo_caminho = carregar_ultimo_caminho(registros)
    print(f"\nPasta padrão atual: {ultimo_caminho}")
    entrada = input("Caminho de destino (Enter para usar a pasta acima): ").strip()

    if entrada == "":
        pasta_escolhida = ultimo_caminho
    else:
        pasta_escolhida = Path(entrada).expanduser().resolve()

    pasta_escolhida.mkdir(parents=True, exist_ok=True)
    registros["ultimo_caminho"] = str(pasta_escolhida)
    salvar_registros(registros)
    return pasta_escolhida


def escolher_modo(registros: dict[str, Any]) -> str:
    ultima_opcao = registros.get("opcao_do_que_baixar")
    tem_ultima = ultima_opcao in DESCRICOES_MODO

    print("\nO que você quer baixar?")
    print("1 - Só áudio")
    print("2 - Só vídeo (sem áudio)")
    print("3 - Vídeo com áudio")
    if tem_ultima and ultima_opcao is not None:
        print(f"4 - Última opção selecionada ({DESCRICOES_MODO[ultima_opcao]})")

    opcoes_validas = {"1", "2", "3", "4"} if tem_ultima else {"1", "2", "3"}
    prompt_opcoes = "1/2/3/4" if tem_ultima else "1/2/3"

    while True:
        escolha = input(f"Escolha ({prompt_opcoes} ou Enter para 3 - Vídeo com áudio): ").strip()

        if escolha == "":
            modo_efetivo = "3"
        elif escolha in opcoes_validas:
            if escolha == "4" and ultima_opcao is not None:
                modo_efetivo = ultima_opcao
            else:
                modo_efetivo = escolha
        else:
            print(f"Opção inválida. Digite {prompt_opcoes} ou pressione Enter.")
            continue

        registros["opcao_do_que_baixar"] = modo_efetivo
        salvar_registros(registros)
        return modo_efetivo


def escolher_resolucao(alturas_disponiveis: list[int], registros: dict[str, Any]) -> int:
    ultima_resolucao = _parse_resolucao(registros.get("resolução"))

    if alturas_disponiveis:
        opcoes_str = ", ".join(f"{h}p" for h in alturas_disponiveis)
        print(f"\nResoluções disponíveis: {opcoes_str}")
    else:
        print("\nNão foi possível listar resoluções exatas; informe uma resolução válida.")

    if ultima_resolucao is not None:
        print(f"Última resolução salva: {ultima_resolucao}p")
        mensagem_prompt = (
            f"Qual resolução desejada? (ex: 1080, 720, 480 ou Enter para {ultima_resolucao}p): "
        )
    else:
        mensagem_prompt = (
            "Qual resolução desejada? (ex: 1080, 720, 480 — obrigatório informar um valor válido): "
        )

    while True:
        entrada = input(mensagem_prompt).strip()

        if entrada == "":
            if ultima_resolucao is not None:
                registros["resolução"] = ultima_resolucao
                salvar_registros(registros)
                return ultima_resolucao
            print("Não há resolução salva ainda. Digite um número válido (ex: 1080, 720 ou 480).")
            continue

        resolucao_digitada = _parse_resolucao(entrada)
        if resolucao_digitada is not None:
            registros["resolução"] = resolucao_digitada
            salvar_registros(registros)
            return resolucao_digitada

        print("Valor inválido. Digite um número positivo válido (ex: 1080, 720 ou 480).")


def criar_hooks(estado_arquivo: dict[str, str | None]) -> tuple[Any, Any]:
    def hook_progresso(d: dict[str, Any]) -> None:
        status = d.get("status")
        if status == "downloading":
            pct = (d.get("_percent_str") or "0.0%").strip()
            velocidade = (d.get("_speed_str") or "N/A").strip()
            eta = (d.get("_eta_str") or "N/A").strip()
            print(f"\rBaixando: {pct} | Vel: {velocidade} | ETA: {eta}", end="", flush=True)
        elif status == "finished":
            print("\nDownload concluído. Finalizando arquivo...")
            if not estado_arquivo["caminho"] and d.get("filename"):
                estado_arquivo["caminho"] = str(Path(d["filename"]).resolve())

    def hook_pos_processamento(d: dict[str, Any]) -> None:
        if d.get("status") == "finished":
            info_dict = d.get("info_dict") or {}
            filepath = info_dict.get("filepath") or d.get("filepath")
            if filepath:
                estado_arquivo["caminho"] = str(Path(filepath).resolve())

    return hook_progresso, hook_pos_processamento


def obter_info_e_alturas(url: str) -> tuple[dict[str, Any] | None, list[int]]:
    ydl_opts = {
        "quiet": True,
        "no_warnings": True,
        "noplaylist": True,
    }
    with YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=False)

    if not info:
        return None, []

    alturas = sorted(
        {
            int(fmt["height"])
            for fmt in (info.get("formats") or [])
            if fmt.get("height") and fmt.get("vcodec") != "none"
        },
        reverse=True,
    )
    return info, alturas


def montar_seletor_formato(modo: str, altura: int | None) -> str:
    if modo == "1":
        return "bestaudio/best"

    if modo == "2":
        if altura:
            return f"bestvideo[height<={altura}][vcodec!=none]/bestvideo[vcodec!=none]/best"
        return "bestvideo[vcodec!=none]/best"

    # modo == "3": vídeo com áudio
    if altura:
        return (
            f"bestvideo[height<={altura}]+bestaudio/best[height<={altura}]/"
            f"bestvideo+bestaudio/best"
        )
    return "bestvideo+bestaudio/best"


def baixar_midia(url: str, modo: str, altura: int | None, pasta_destino: Path) -> str | None:
    estado_arquivo: dict[str, str | None] = {"caminho": None}
    hook_progresso, hook_pos_processamento = criar_hooks(estado_arquivo)

    ydl_opts: dict[str, Any] = {
        "format": montar_seletor_formato(modo, altura),
        "paths": {"home": str(pasta_destino)},
        "progress_hooks": [hook_progresso],
        "postprocessor_hooks": [hook_pos_processamento],
        "quiet": True,
        "no_warnings": True,
    }

    if modo == "1":
        ydl_opts["postprocessors"] = [
            {
                "key": "FFmpegExtractAudio",
                "preferredcodec": "mp3",
                "preferredquality": "192",
            }
        ]
    elif modo == "3":
        ydl_opts["merge_output_format"] = "mp4"

    with YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=True)

    if not estado_arquivo["caminho"] and info:
        with YoutubeDL(ydl_opts) as ydl:
            previsto = ydl.prepare_filename(info)
            if modo == "1":
                previsto = str(Path(previsto).with_suffix(".mp3"))
            estado_arquivo["caminho"] = str(Path(previsto).resolve())

    return estado_arquivo["caminho"]


def main() -> None:
    url = input("URL: ").strip()
    if not url:
        print("URL vazia.")
        return

    registros = carregar_registros()
    pasta_destino = escolher_pasta_destino(registros)

    try:
        info, alturas = obter_info_e_alturas(url)
    except DownloadError as exc:
        print(f"Erro ao consultar a URL: {exc}")
        return

    if not info:
        print("Não foi possível obter informações do vídeo.")
        return

    modo = escolher_modo(registros)
    altura: int | None = None if modo == "1" else escolher_resolucao(alturas, registros)

    try:
        caminho_final = baixar_midia(url, modo, altura, pasta_destino)
        if caminho_final:
            print(f"Processo finalizado com sucesso! Arquivo salvo em: {caminho_final}")
        else:
            print("Processo finalizado com sucesso!")
    except DownloadError as exc:
        print(f"\nErro durante o download: {exc}")


if __name__ == "__main__":
    main()