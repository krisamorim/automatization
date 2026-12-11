import json
from pathlib import Path
from typing import Any
from yt_dlp import YoutubeDL
from yt_dlp.utils import DownloadError

ARQUIVO_CONFIG = Path(__file__).resolve().parent / "ultimo_caminho.json"


def carregar_ultimo_caminho() -> Path:
    if ARQUIVO_CONFIG.exists():
        try:
            dados = json.loads(ARQUIVO_CONFIG.read_text(encoding="utf-8"))
            caminho_salvo = dados.get("ultimo_caminho")
            if caminho_salvo:
                return Path(caminho_salvo).expanduser().resolve()
        except (OSError, json.JSONDecodeError):
            pass
    return Path.cwd().resolve()


def salvar_ultimo_caminho(pasta: Path) -> None:
    try:
        ARQUIVO_CONFIG.write_text(
            json.dumps({"ultimo_caminho": str(pasta.resolve())}, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
    except OSError as exc:
        print(f"Aviso: não foi possível salvar o último caminho ({exc}).")


def escolher_pasta_destino() -> Path:
    ultimo_caminho = carregar_ultimo_caminho()
    print(f"\nPasta padrão atual: {ultimo_caminho}")
    entrada = input("Caminho de destino (Enter para usar a pasta acima): ").strip()

    if entrada == "":
        pasta_escolhida = ultimo_caminho
    else:
        pasta_escolhida = Path(entrada).expanduser().resolve()

    pasta_escolhida.mkdir(parents=True, exist_ok=True)
    salvar_ultimo_caminho(pasta_escolhida)
    return pasta_escolhida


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


def escolher_modo() -> str:
    print("\nO que você quer baixar?")
    print("1 - Só áudio")
    print("2 - Só vídeo (sem áudio)")
    print("3 - Vídeo com áudio")
    while True:
        escolha = input("Escolha (1/2/3): ").strip()
        if escolha in {"1", "2", "3"}:
            return escolha
        print("Opção inválida. Digite 1, 2 ou 3.")


def escolher_resolucao(alturas_disponiveis: list[int]) -> int | None:
    if alturas_disponiveis:
        opcoes_str = ", ".join(f"{h}p" for h in alturas_disponiveis)
        print(f"\nResoluções disponíveis: {opcoes_str}")
    else:
        print("\nNão foi possível listar resoluções exatas; será usada a melhor disponível.")

    while True:
        entrada = input("Qual resolução desejada? (ex: 1080, 720, 480 ou Enter para melhor): ").strip()
        if entrada == "":
            return None
        entrada_limpa = entrada.lower().removesuffix("p")
        if entrada_limpa.isdigit() and int(entrada_limpa) > 0:
            return int(entrada_limpa)
        print("Digite um número válido (ex: 1080 ou 720) ou pressione Enter.")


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

    pasta_destino = escolher_pasta_destino()

    try:
        info, alturas = obter_info_e_alturas(url)
    except DownloadError as exc:
        print(f"Erro ao consultar a URL: {exc}")
        return

    if not info:
        print("Não foi possível obter informações do vídeo.")
        return

    modo = escolher_modo()
    altura = None if modo == "1" else escolher_resolucao(alturas)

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