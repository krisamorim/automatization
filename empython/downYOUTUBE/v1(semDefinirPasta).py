from typing import Any
from yt_dlp import YoutubeDL
from yt_dlp.utils import DownloadError


def hook_progresso(d: dict[str, Any]) -> None:
    status = d.get("status")
    if status == "downloading":
        pct = (d.get("_percent_str") or "0.0%").strip()
        velocidade = (d.get("_speed_str") or "N/A").strip()
        eta = (d.get("_eta_str") or "N/A").strip()
        print(f"\rBaixando: {pct} | Vel: {velocidade} | ETA: {eta}", end="", flush=True)
    elif status == "finished":
        print("\nDownload concluído. Finalizando arquivo...")


def obter_info_e_alturas(url: str) -> tuple[dict[str, Any] | None, list[int]]:
    ydl_opts = {
        "quiet": True,
        "no_warnings": True,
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


def baixar_midia(url: str, modo: str, altura: int | None) -> None:
    ydl_opts: dict[str, Any] = {
        "format": montar_seletor_formato(modo, altura),
        "progress_hooks": [hook_progresso],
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
        ydl.download([url])


def main() -> None:
    url = input("URL: ").strip()
    if not url:
        print("URL vazia.")
        return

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
        baixar_midia(url, modo, altura)
        print("Processo finalizado com sucesso!")
    except DownloadError as exc:
        print(f"\nErro durante o download: {exc}")


if __name__ == "__main__":
    main()