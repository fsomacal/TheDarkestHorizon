import sys
import argparse


def main():
    if sys.stdout and hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass
    if sys.stderr and hasattr(sys.stderr, "reconfigure"):
        try:
            sys.stderr.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass

    parser = argparse.ArgumentParser(description="The Darkest Horizon - Roguelike Deckbuilder")
    parser.add_argument("--headless", action="store_true", help="Executa o benchmark de simulação sem interface gráfica")
    parser.add_argument("--runs", type=int, default=10, help="Número de execuções no modo headless (padrão: 10)")
    parser.add_argument("--ai", action="store_true", help="Inicia o jogo com a IA autônoma ativada na interface gráfica")
    parser.add_argument("--speed", type=float, default=0.35, help="Intervalo de ação da IA em segundos na GUI (padrão: 0.35)")
    parser.add_argument("--seed", type=int, default=42, help="Semente para o benchmark headless")
    parser.add_argument("--difficulty", type=str, default="medio", choices=["facil", "medio", "dificil"], help="Dificuldade para o benchmark headless")
    args = parser.parse_args()

    if args.headless:
        import run_headless
        sys.argv = ["run_headless.py", "--runs", str(args.runs), "--seed", str(args.seed), "--difficulty", args.difficulty]
        run_headless.main()
    else:
        print(f"Iniciando modo Gráfico (Pygame){' com IA Ativa' if args.ai else ''}...")
        import gui
        gui.run_game(ai_player=args.ai, ai_speed=args.speed)


if __name__ == "__main__":
    main()